"""
Routes and views for the flask application.
"""

from datetime import datetime
from flask import render_template,request
from Utils import app
from Utils.github_process import get_push_event

@app.route('/')
@app.route('/home')
def home():
    """Renders the home page."""
    return render_template(
        'index.html',
        title='Home Page',
        year=datetime.now().year,
    )

@app.route('/githook', methods=['post','get'])
def githook():
    output=request.get_json()
    get_push_event(output)
    return 'success'
