from django.shortcuts import render, redirect
from django.urls import reverse
from django.http import HttpResponseRedirect
from markdown2 import Markdown
import random

from . import util


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def entry(request, title):
    content = util.get_entry(title)
    
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "title": title
        })
    
    markdowner = Markdown()
    html_content = markdowner.convert(content)
    
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })


def search(request):
    query = request.GET.get('q', '').strip()
    
    if not query:
        return redirect('encyclopedia:index')
    
    # Check for exact match
    content = util.get_entry(query)
    if content is not None:
        return redirect('encyclopedia:entry', title=query)
    
    # Find partial matches
    all_entries = util.list_entries()
    matches = [entry for entry in all_entries if query.lower() in entry.lower()]
    
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "matches": matches
    })


def new_page(request):
    if request.method == "POST":
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        
        if not title or not content:
            return render(request, "encyclopedia/new.html", {
                "error": "Both title and content are required.",
                "title": title,
                "content": content
            })
        
        # Check if entry already exists
        if util.get_entry(title) is not None:
            return render(request, "encyclopedia/new.html", {
                "error": f"An entry with the title '{title}' already exists.",
                "title": title,
                "content": content
            })
        
        # Save the new entry
        util.save_entry(title, content)
        return redirect('encyclopedia:entry', title=title)
    
    return render(request, "encyclopedia/new.html")


def edit(request, title):
    content = util.get_entry(title)
    
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "title": title
        })
    
    if request.method == "POST":
        new_content = request.POST.get('content', '').strip()
        
        if not new_content:
            return render(request, "encyclopedia/edit.html", {
                "title": title,
                "content": content,
                "error": "Content cannot be empty."
            })
        
        util.save_entry(title, new_content)
        return redirect('encyclopedia:entry', title=title)
    
    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })


def random_page(request):
    entries = util.list_entries()
    if entries:
        random_entry = random.choice(entries)
        return redirect('encyclopedia:entry', title=random_entry)
    return redirect('encyclopedia:index')