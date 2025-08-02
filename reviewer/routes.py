from flask import Blueprint, render_template, request, redirect, url_for, session, current_app

reviewer_bp = Blueprint('reviewer', __name__, url_prefix='/reviewer')

# 리뷰어 대시보드 - 제목 검색 기능 포함
@reviewer_bp.route('/dashboard')
def dashboard():
    if 'loggedin' not in session or session.get('role') != 'reviewer':
        return redirect(url_for('auth.login'))

    query = request.args.get('query', '').strip()
    cursor = current_app.mysql.connection.cursor()

    if query:
        cursor.execute("""
            SELECT * FROM posts
            WHERE is_recruiting = TRUE AND is_deleted = FALSE AND title LIKE %s
        """, (f"%{query}%",))
    else:
        cursor.execute("""
            SELECT * FROM posts
            WHERE is_recruiting = TRUE AND is_deleted = FALSE
        """)

    posts = cursor.fetchall()
    cursor.close()

    return render_template('reviewer/dashboard.html', posts=posts)

# 모집글 상세 보기
@reviewer_bp.route('/post/<int:post_id>')
def view_post(post_id):
    if 'loggedin' not in session or session.get('role') != 'reviewer':
        return redirect(url_for('auth.login'))

    user_id = session['user_id']
    cursor = current_app.mysql.connection.cursor()

    # 삭제된 글은 표시되지 않도록 필터
    cursor.execute("SELECT * FROM posts WHERE id = %s AND is_deleted = FALSE", (post_id,))
    post = cursor.fetchone()

    if not post:
        cursor.close()
        return "해당 글을 찾을 수 없습니다.", 404

    cursor.execute("SELECT * FROM reviewer_post WHERE reviewer_id = %s AND post_id = %s", (user_id, post_id))
    has_accepted = cursor.fetchone() is not None
    cursor.close()

    return render_template('reviewer/view_post.html', post=post, has_accepted=has_accepted)

# 리뷰 신청 처리
@reviewer_bp.route('/accept/<int:post_id>', methods=['POST'])
def accept_post(post_id):
    if 'loggedin' not in session or session.get('role') != 'reviewer':
        return redirect(url_for('auth.login'))

    user_id = session['user_id']
    cursor = current_app.mysql.connection.cursor()

    # 삭제된 글에 대한 신청 방지
    cursor.execute("SELECT id FROM posts WHERE id = %s AND is_deleted = FALSE", (post_id,))
    if cursor.fetchone() is None:
        cursor.close()
        return "해당 글이 존재하지 않거나 삭제되었습니다.", 400

    cursor.execute("INSERT IGNORE INTO reviewer_post (reviewer_id, post_id) VALUES (%s, %s)", (user_id, post_id))
    current_app.mysql.connection.commit()
    cursor.close()

    return redirect(url_for('reviewer.view_post', post_id=post_id))

# 분석 페이지 진입 (임시)
@reviewer_bp.route('/analyze/<int:post_id>')
def analyze(post_id):
    if 'loggedin' not in session or session.get('role') != 'reviewer':
        return redirect(url_for('auth.login'))

    return f"{post_id}번 영상 분석 페이지입니다. (추후 구현 예정)"
