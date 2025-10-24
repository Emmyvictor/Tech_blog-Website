from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from taggit.models import Tag
from .models import Post, Category
from .forms import PostForm, SearchForm
from engagement.models import Comment, Like, Bookmark


def home(request):
    # Get all published posts
    posts_list = (
        Post.objects.filter(status="published")
        .select_related("author", "category")
        .prefetch_related("tags")
    )

    # Search functionality
    search_query = request.GET.get("q", "")
    if search_query:
        posts_list = posts_list.filter(
            Q(title__icontains=search_query)
            | Q(content__icontains=search_query)
            | Q(tags__name__icontains=search_query)
            | Q(author__username__icontains=search_query)
        ).distinct()

    # Filter by category
    category_slug = request.GET.get("category")
    if category_slug:
        posts_list = posts_list.filter(category__slug=category_slug)

    # Filter by tag
    tag_slug = request.GET.get("tag")
    if tag_slug:
        posts_list = posts_list.filter(tags__slug=tag_slug)

    # Filter by tech stack
    tech_stack = request.GET.get("stack")
    if tech_stack:
        posts_list = posts_list.filter(author__profile__tech_stack=tech_stack)

    # Sorting
    sort_by = request.GET.get("sort", "-created_at")
    if sort_by == "popular":
        posts_list = posts_list.annotate(like_count=Count("likes")).order_by(
            "-like_count", "-created_at"
        )
    elif sort_by == "trending":
        posts_list = posts_list.order_by("-views", "-created_at")
    else:
        posts_list = posts_list.order_by(sort_by)

    # Pagination
    paginator = Paginator(posts_list, 10)
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    # Get categories and popular tags
    categories = Category.objects.all()
    popular_tags = Tag.objects.annotate(
        num_posts=Count("taggit_taggeditem_items")
    ).order_by("-num_posts")[:10]

    context = {
        "posts": posts,
        "categories": categories,
        "popular_tags": popular_tags,
        "search_query": search_query,
        "current_category": category_slug,
        "current_tag": tag_slug,
        "current_stack": tech_stack,
        "sort_by": sort_by,
    }
    return render(request, "blog/home.html", context)


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")

    # Increment views
    post.views += 1
    post.save(update_fields=["views"])

    # Get comments
    comments = (
        post.comments.filter(parent=None)
        .select_related("author")
        .prefetch_related("replies")
    )

    # Check if user has liked/bookmarked
    user_liked = False
    user_bookmarked = False
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(user=request.user, post=post).exists()
        user_bookmarked = Bookmark.objects.filter(user=request.user, post=post).exists()

    # Get related posts
    related_posts = (
        Post.objects.filter(
            Q(category=post.category) | Q(tags__in=post.tags.all()), status="published"
        )
        .exclude(id=post.id)
        .distinct()[:4]
    )

    context = {
        "post": post,
        "comments": comments,
        "user_liked": user_liked,
        "user_bookmarked": user_bookmarked,
        "related_posts": related_posts,
    }
    return render(request, "blog/post_detail.html", context)


@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            if post.status == "published":
                post.published_at = timezone.now()
            post.save()
            form.save_m2m()  # Save tags
            messages.success(request, "Post created successfully!")
            return redirect("blog:post_detail", slug=post.slug)
    else:
        form = PostForm()

    return render(request, "blog/create_post.html", {"form": form})


@login_required
def edit_post(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            if post.status == "published" and not post.published_at:
                post.published_at = timezone.now()
            post.save()
            form.save_m2m()
            messages.success(request, "Post updated successfully!")
            return redirect("blog:post_detail", slug=post.slug)
    else:
        form = PostForm(instance=post)

    return render(request, "blog/edit_post.html", {"form": form, "post": post})


@login_required
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)

    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect("accounts:profile", username=request.user.username)

    return render(request, "blog/delete_post.html", {"post": post})


@login_required
def my_posts(request):
    posts = Post.objects.filter(author=request.user).order_by("-created_at")

    # Filter by status
    status = request.GET.get("status")
    if status:
        posts = posts.filter(status=status)

    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    context = {
        "posts": posts,
        "current_status": status,
    }
    return render(request, "blog/my_posts.html", context)


def category_posts(request, slug):
    category = get_object_or_404(Category, slug=slug)
    posts_list = Post.objects.filter(category=category, status="published").order_by(
        "-created_at"
    )

    paginator = Paginator(posts_list, 10)
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    context = {
        "category": category,
        "posts": posts,
    }
    return render(request, "blog/category_posts.html", context)


def tag_posts(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    posts_list = Post.objects.filter(tags__slug=slug, status="published").order_by(
        "-created_at"
    )

    paginator = Paginator(posts_list, 10)
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    context = {
        "tag": tag,
        "posts": posts,
    }
    return render(request, "blog/tag_posts.html", context)


@login_required
def bookmarked_posts(request):
    bookmarks = (
        Bookmark.objects.filter(user=request.user)
        .select_related("post")
        .order_by("-created_at")
    )

    paginator = Paginator(bookmarks, 10)
    page_number = request.GET.get("page")
    bookmarks = paginator.get_page(page_number)

    return render(request, "blog/bookmarked_posts.html", {"bookmarks": bookmarks})


def search(request):
    form = SearchForm(request.GET)
    posts = []
    query = ""

    if form.is_valid():
        query = form.cleaned_data.get("query")
        if query:
            posts = (
                Post.objects.filter(
                    Q(title__icontains=query)
                    | Q(content__icontains=query)
                    | Q(tags__name__icontains=query)
                    | Q(author__username__icontains=query),
                    status="published",
                )
                .distinct()
                .order_by("-created_at")
            )

    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    context = {
        "form": form,
        "posts": posts,
        "query": query,
    }
    return render(request, "blog/search.html", context)
