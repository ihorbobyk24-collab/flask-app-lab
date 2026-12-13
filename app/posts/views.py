from flask import (
    render_template, redirect, url_for,
    flash, session, request, abort
)
from flask_wtf import FlaskForm

from app import db
from . import post_bp
from .models import Post
from .forms import PostForm


@post_bp.route('/create', methods=['GET', 'POST'])
def create_post():
    form = PostForm()

    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.enabled.data,
            posted=form.publish_date.data,
            category=form.category.data,
            author=session.get('username') or 'Anonymous'
        )

        db.session.add(post)
        db.session.commit()

        flash('Пост успішно створено!', 'success')

        return redirect(url_for('posts.post_list'))

    return render_template(
        'posts/add_post.html',
        form=form,
        title='Створення поста'
    )


@post_bp.route('')
def post_list():
    stmt = (
        db.select(Post)
        .where(Post.is_active == True)
        .order_by(Post.posted.desc())
    )

    posts = db.session.scalars(stmt).all()

    return render_template(
        'posts/all_posts.html',
        posts=posts,
        title='Усі публікації'
    )


@post_bp.route('/<int:id>')
def post_detail(id):
    post = db.get_or_404(Post, id)

    return render_template(
        'posts/detail_post.html',
        post=post,
        title=post.title
    )


@post_bp.route('/<int:id>/update', methods=['GET', 'POST'])
def edit_post(id):
    post = db.get_or_404(Post, id)
    form = PostForm(obj=post)

    if request.method == 'GET':
        form.enabled.data = post.is_active
        form.publish_date.data = post.posted

    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.enabled.data
        post.posted = form.publish_date.data
        post.category = form.category.data

        db.session.commit()

        flash('Пост успішно оновлено!', 'success')

        return redirect(
            url_for('posts.post_detail', id=post.id)
        )

    return render_template(
        'posts/add_post.html',
        form=form,
        title='Редагування поста'
    )


@post_bp.route('/<int:id>/delete', methods=['GET', 'POST'])
def delete_post(id):
    post = db.get_or_404(Post, id)
    form = FlaskForm()

    if form.validate_on_submit():
        db.session.delete(post)
        db.session.commit()

        flash('Пост успішно видалено!', 'success')

        return redirect(url_for('posts.post_list'))

    if request.method == 'POST':
        abort(400)

    return render_template(
        'posts/delete_confirm.html',
        post=post,
        form=form,
        title='Видалення поста'
    )