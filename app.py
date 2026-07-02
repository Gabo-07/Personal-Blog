import os
import markdown
from flask import Flask, render_template, request, session, redirect, url_for, flash

app = Flask(__name__)

# Clave secreta para que Flask pueda firmar las sesiones de forma segura
app.secret_key = 'clave-secreta-blog-2026'

# Credenciales del administrador (directo en el código, como piden las instrucciones)
ADMIN_USER = 'admin'
ADMIN_PASS = 'password123'

POSTS_DIR = 'posts'

def get_post(slug):
    """Lee un archivo markdown específico y devuelve su HTML y metadatos."""
    file_path = os.path.join(POSTS_DIR, f"{slug}.md")
    if not os.path.exists(file_path):
        return None
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    md = markdown.Markdown(extensions=['meta'])
    html_content = md.convert(text)
    title = md.Meta.get('title', ['Sin Título'])[0]
    date = md.Meta.get('date', ['Sin Fecha'])[0]
    return {
        'slug': slug,
        'title': title,
        'date': date,
        'content': html_content
    }

def get_all_posts():
    """Lee todos los archivos .md en la carpeta posts y los devuelve."""
    posts = []
    if not os.path.exists(POSTS_DIR):
        os.makedirs(POSTS_DIR)
    for filename in os.listdir(POSTS_DIR):
        if filename.endswith('.md'):
            slug = filename[:-3]
            post = get_post(slug)
            if post:
                posts.append(post)
    posts.sort(key=lambda x: x['date'], reverse=True)
    return posts

# --- RUTAS PÚBLICAS ---

@app.route('/')
def index():
    posts = get_all_posts()
    return render_template('index.html', posts=posts)

@app.route('/post/<slug>')
def post(slug):
    post_data = get_post(slug)
    if not post_data:
        return "Artículo no encontrado", 404
    return render_template('post.html', post=post_data)

# --- AUTENTICACIÓN ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USER and password == ADMIN_PASS:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        flash('Usuario o contraseña incorrectos.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# --- RUTAS DE ADMINISTRACIÓN ---

@app.route('/admin')
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    posts = get_all_posts()
    return render_template('admin.html', posts=posts)

@app.route('/admin/crear', methods=['GET', 'POST'])
def crear():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form.get('title')
        date = request.form.get('date')
        content = request.form.get('content')
        # Generamos el slug a partir del título (minúsculas, espacios -> guiones)
        slug = title.lower().strip().replace(' ', '-')
        file_path = os.path.join(POSTS_DIR, f"{slug}.md")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Title: {title}\nDate: {date}\n\n{content}")
        return redirect(url_for('admin'))
    return render_template('admin_form.html', post=None, action='Crear')

@app.route('/admin/editar/<slug>', methods=['GET', 'POST'])
def editar(slug):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    file_path = os.path.join(POSTS_DIR, f"{slug}.md")
    if request.method == 'POST':
        title = request.form.get('title')
        date = request.form.get('date')
        content = request.form.get('content')
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Title: {title}\nDate: {date}\n\n{content}")
        return redirect(url_for('admin'))
    # Leemos el archivo raw (sin convertir a HTML) para pre-rellenar el formulario
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    raw_title = lines[0].replace('Title: ', '').strip()
    raw_date = lines[1].replace('Date: ', '').strip()
    raw_content = ''.join(lines[3:]).strip()
    post_data = {'slug': slug, 'title': raw_title, 'date': raw_date, 'content': raw_content}
    return render_template('admin_form.html', post=post_data, action='Editar')

@app.route('/admin/eliminar/<slug>', methods=['POST'])
def eliminar(slug):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    file_path = os.path.join(POSTS_DIR, f"{slug}.md")
    if os.path.exists(file_path):
        os.remove(file_path)
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
