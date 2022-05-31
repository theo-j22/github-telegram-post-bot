
from flask import request,Response
from Utils import app
from Utils.github_process import get_push_event

@app.route('/githook', methods=['post','get'])
def githook():
    try:
        data=request.get_json()
        print(data)
        get_push_event(data)
        return 'Success'
    except Exception as e:
        print(e)
        return 'Success'