from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render
from .forms import UserForm
from .models import Profile


def signup(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get('email', '')
            user.save()
            Profile.objects.create(
                user=user,
                role=form.cleaned_data['role'],
                nickname=form.cleaned_data.get('nickname', ''),
            )
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user)
            return redirect('games:index')
    else:
        form = UserForm()
    return render(request, 'common/signup.html', {'form': form})
