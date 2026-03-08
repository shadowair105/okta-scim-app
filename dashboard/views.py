from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group
from .models import RequestLog
import urllib.request
import json
from django.views.decorators.http import require_POST

def index(request):
    users = User.objects.prefetch_related('groups').order_by('-date_joined')
    return render(request, 'dashboard/index.html', {'users': users})

def groups_index(request):
    groups = Group.objects.all()
    for group in groups:
        group.user_count = group.user_set.count()
    return render(request, 'dashboard/groups.html', {
        'groups': groups
    })

def logs_index(request):
    logs = RequestLog.objects.all()[:50] # Top 50 latest logs
    return render(request, 'dashboard/logs.html', {'logs': logs})

def settings_index(request):
    ngrok_url = "https://[your-ngrok-url].ngrok-free.app/scim/v2/"
    try:
        # Ngrok's local API is usually on 4040. Since Django is in a container on Mac, host.docker.internal works to reach host
        req = urllib.request.Request("http://host.docker.internal:4040/api/tunnels")
        with urllib.request.urlopen(req, timeout=2) as response:
            data = json.loads(response.read())
            if data and "tunnels" in data and len(data["tunnels"]) > 0:
                for tunnel in data["tunnels"]:
                    if tunnel["public_url"].startswith("https://"):
                        ngrok_url = tunnel["public_url"] + "/scim/v2/"
                        break
    except Exception as e:
        print("Failed to fetch ngrok API:", e)

    user_count = User.objects.count()
    context = {
        'ngrok_url': ngrok_url,
        'user_count': user_count,
        'max_capacity': 200, 
    }
    return render(request, 'dashboard/settings.html', context)

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@require_POST
def reset_database(request):
    User.objects.filter(is_superuser=False).delete()
    Group.objects.all().delete()
    RequestLog.objects.all().delete()
    return redirect('settings_index')
