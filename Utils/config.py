from os import path
import json

base_path=''

def get_bot_key():
    config=base_path+'config.json'
    data={}
    if(path.exists(config)):
      f = open(config, "r")
      data=f.read()
      data = json.loads(data)
      f.close()
    return data.get('bot_key'),data.get('post_to')

def read_file(file_name):
    data=base_path+file_name
    if(path.exists(data)):
        f = open(data, "r")
        data=f.read()
        data = json.loads(data)
        f.close()
    else:
        data={}
        write_file(file_name,data)  
    return data

def write_file(file_name,content):
    path=base_path+file_name
    f = open(path, "w")
    f.write(json.dumps(content))
