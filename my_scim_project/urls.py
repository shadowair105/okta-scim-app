"""
URL configuration for my_scim_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django_scim.adapters import SCIMUser, SCIMGroup
from django_scim.views import UsersView, GroupsView

# Monkeypatch django-scim2 to use Django's built-in `id` instead of `scim_id`
SCIMUser.id_field = 'id'
SCIMGroup.id_field = 'id'
UsersView.lookup_field = 'id'
GroupsView.lookup_field = 'id'

# Monkeypatch native Django User to mock `scim_groups` since django-scim2 expects it for Group operations
from django.contrib.auth.models import User, Group
User.scim_groups = property(lambda self: self.groups)

# Monkeypatch native Django Group to mock `scim_external_id` and `scim_id` for PATCH compatibility
def get_external_id(self): return None
def set_external_id(self, value): pass
Group.scim_external_id = property(get_external_id, set_external_id)

def get_scim_id(self): return self.id
def set_scim_id(self, value): pass
Group.scim_id = property(get_scim_id, set_scim_id)

# Monkeypatch django-scim2 to parse members during POST
original_from_dict = SCIMGroup.from_dict
def group_from_dict(self, d):
    original_from_dict(self, d)
    if 'members' in d:
        self._members_to_add = [int(m.get('value')) for m in d.get('members', []) if m.get('value')]

original_group_save = SCIMGroup.save
def group_save(self, *args, **kwargs):
    original_group_save(self, *args, **kwargs)
    if hasattr(self, '_members_to_add'):
        self.obj.user_set.clear()
        users = User.objects.filter(id__in=self._members_to_add)
        self.obj.user_set.add(*users)

SCIMGroup.from_dict = group_from_dict
SCIMGroup.save = group_save

original_handle_add = SCIMGroup.handle_add
def group_handle_add(self, path, value, operation):
    from django_scim.exceptions import BadRequestError
    from django.contrib.auth import get_user_model
    if path.first_path == ('members', None, None):
        members = value or []
        ids = [int(member.get('value')) for member in members if member.get('value')]
        users = get_user_model().objects.filter(id__in=ids)
        if len(ids) != users.count():
            raise BadRequestError('Can not add a non-existent user to group')
        
        # Save group first so we can add M2M relation
        if not self.obj.pk:
            self.obj.save()
            
        for user in users:
            self.obj.user_set.add(user)
    else:
        original_handle_add(self, path, value, operation)

SCIMGroup.handle_add = group_handle_add

urlpatterns = [
    path('admin/', admin.site.urls),
    path('scim/v2/', include('django_scim.urls', namespace='scim')),
    path('', include('dashboard.urls')),
]
