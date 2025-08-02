from flask import Blueprint, render_template, request, redirect, url_for, session, current_app

creator_bp = Blueprint('creator', __name__, url_prefix='/creator')


# 크리에이터 대시보드
@creator_bp.route('/dashboard')
def dashboard():
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    username = session.get('username')
    user_id = session.get('user_id')

    cursor = current_app.mysql.connection.cursor()
    cursor.execute("""
        SELECT * FROM posts 
        WHERE creator_id = %s AND is_deleted = FALSE
        ORDER BY id DESC
    """, (user_id,))
    posts = cursor.fetchall()
    cursor.close()

    return render_template('creator/dashboard.html', username=username, posts=posts)


# 감정 + 시선 분석 기반 숏폼 제작 페이지
@creator_bp.route('/emo_gaze_tool')
def emo_gaze_tool():
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    username = session.get('username')
    user_id = session.get('user_id')

    cursor = current_app.mysql.connection.cursor()
    cursor.execute("""
        SELECT * FROM posts 
        WHERE creator_id = %s AND is_deleted = FALSE
        ORDER BY id DESC
    """, (user_id,))
    posts = cursor.fetchall()
    cursor.close()

    return render_template('creator/emo_gaze_tool.html', username=username, posts=posts)


# 타임스탬프 기반 숏폼 제작 페이지
@creator_bp.route('/timestamp_tool')
def timestamp_tool():
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))
    return render_template('creator/timestamp_tool.html')


# 리뷰어 모집글 등록
@creator_bp.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        video_link = request.form['video_link']
        creator_id = session['user_id']

        db = current_app.mysql.connection.cursor()
        db.execute("INSERT INTO posts (creator_id, title, description, video_link) VALUES (%s, %s, %s, %s)",
                   (creator_id, title, description, video_link))
        current_app.mysql.connection.commit()

        # 방금 등록한 글 ID 가져오기
        db.execute("SELECT LAST_INSERT_ID() AS id")
        result = db.fetchone()
        post_id = result['id']
        db.close()

        return render_template('creator/create_complete.html', post_id=post_id)

    return render_template('creator/create_post.html')


# 모집글 상세 보기
@creator_bp.route('/post/<int:post_id>')
def view_post(post_id):
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    cursor = current_app.mysql.connection.cursor()
    cursor.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
    post = cursor.fetchone()
    cursor.close()

    return render_template('creator/view_post.html', post=post)


# 모집 상태 변경 (모집 완료 or 다시 모집)
@creator_bp.route('/toggle_recruiting/<int:post_id>', methods=['POST'])
def toggle_recruiting(post_id):
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    cursor = current_app.mysql.connection.cursor()
    cursor.execute("SELECT is_recruiting FROM posts WHERE id = %s", (post_id,))
    current_status = cursor.fetchone()['is_recruiting']

    new_status = not current_status
    cursor.execute("UPDATE posts SET is_recruiting = %s WHERE id = %s", (new_status, post_id))
    current_app.mysql.connection.commit()
    cursor.close()

    return redirect(url_for('creator.view_post', post_id=post_id))


# 모집글 수정
@creator_bp.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    cursor = current_app.mysql.connection.cursor()

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        video_link = request.form['video_link']
        cursor.execute("UPDATE posts SET title = %s, description = %s, video_link = %s WHERE id = %s",
                       (title, description, video_link, post_id))
        current_app.mysql.connection.commit()
        cursor.close()
        return redirect(url_for('creator.view_post', post_id=post_id))

    cursor.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
    post = cursor.fetchone()
    cursor.close()
    return render_template('creator/edit_post.html', post=post)


# 모집글 삭제 (소프트 삭제)
@creator_bp.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    if 'loggedin' not in session or session.get('role') != 'creator':
        return redirect(url_for('auth.login'))

    cursor = current_app.mysql.connection.cursor()
    cursor.execute("UPDATE posts SET is_deleted = TRUE WHERE id = %s", (post_id,))
    current_app.mysql.connection.commit()
    cursor.close()

    return redirect(url_for('creator.dashboard'))
