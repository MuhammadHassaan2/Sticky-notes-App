from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render

from .forms import NoteForm
from .models import Note


def register_view(request):
    if request.user.is_authenticated:
        return redirect("notes:note_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("notes:note_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def note_list(request):
    notes = Note.objects.filter(owner=request.user).order_by("-updated_at", "-created_at")
    return render(request, "notes/note_list.html", {"notes": notes})


@login_required
def note_create(request):
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.owner = request.user
            note.save()
            return redirect("notes:note_list")
    else:
        form = NoteForm()
    return render(request, "notes/note_form.html", {"form": form, "mode": "create"})


def _get_user_note_or_404(user, note_id: int) -> Note:
    try:
        return Note.objects.get(pk=note_id, owner=user)
    except Note.DoesNotExist as exc:
        raise Http404("Note not found") from exc


@login_required
def note_edit(request, note_id: int):
    note = _get_user_note_or_404(request.user, note_id)
    if request.method == "POST":
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            return redirect("notes:note_list")
    else:
        form = NoteForm(instance=note)
    return render(
        request, "notes/note_form.html", {"form": form, "note": note, "mode": "edit"}
    )


@login_required
def note_delete(request, note_id: int):
    note = _get_user_note_or_404(request.user, note_id)
    if request.method == "POST":
        note.delete()
        return redirect("notes:note_list")
    return render(request, "notes/note_confirm_delete.html", {"note": note})
