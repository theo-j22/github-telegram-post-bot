import urllib,json,requests
from datetime import datetime
from Utils.config import get_bot_key,read_file,write_file

def get_push_event(output):
    for item,val in enumerate(output['commits']):
        url=val['url'].replace('github.com','raw.githubusercontent.com').replace('/commit','')
        for item in val['modified']:
            if item.startswith('vanilla') or item.startswith('gapps'):
                url+='/'+item
                file = urllib.request.urlopen(url)
                decoded_line=''
                for line in file:
                    decoded_line += line.decode("utf-8")
                json_get=json.loads(decoded_line)
                data_json=read_file("data.json")
                codename=item.split('/')[1].split('.')[0]
                device_data=read_file("device_data.json").get(codename.lower())
                release_date=datetime.fromtimestamp(json_get['response'][0]['datetime']).date()
                version=json_get['response'][0]['version']
                version_nickname=json_get['response'][0]['filename'].split('-')[2]
                
                if version!=data_json.get(codename,''):
                    data_json[codename]=version
                    final_data={'codename':codename,'release_date':release_date,'version':version,'version_nickname':version_nickname}
                    status=telegram_update(final_data, device_data)
                    if status==200:
                        write_file("data.json",data_json)    
    return 'Success'
    
def telegram_update(data, device_data):    
        xda=device_data.get("deviceXdaLink")
        download_url='https://www.pling.com/p/1422701/#files-panel' 
        post="#Awaken #ROM #{version_nickname} #{device_name}\n\n<strong>Awaken OS {version} {version_nickname} - Android 12.1</strong>\n\n".format(version=data.get('version',''),version_nickname=data.get('version_nickname',''),device_name=device_data.get('deviceName'))
        post+="<strong>Build Date: </strong>{release_date}\n\n".format(release_date=data.get('release_date',''))
        post+="<strong>Device: </strong>{device_name}\n\n".format(device_name=device_data.get('deviceName'))
        post+="<strong>Codename: </strong>{}\n\n".format(data.get('codename','Unknown'))
        post+='''<strong>Maintainer: </strong><a href="{maintainer_tg}">{maintainer_name}</a>\n\n'''.format(maintainer_name=device_data.get("maintainerName"),maintainer_tg=device_data.get("maintainerTgLink"))
        button=[[{'text':'Device Support Group','url':device_data.get("deviceTgSupportGroupLink")},
                {'text':'Join Community','url':'https://t.me/AwakenOSChat'}],
                 [{'text':'Download','url':download_url}]]
        if xda not in (None,'',' '):
            button[1].append({'text':'XDA Link','url':xda}) 
        reply_markup={"inline_keyboard":button}
        banner='https://raw.githubusercontent.com/Project-Awaken/official_devices/12/banner/awaken_banner_v{version}.png'.format(version=data.get('version',''))
        bot_key,post_to=get_bot_key()
        message_url='https://api.telegram.org/bot{}/sendPhoto'.format(bot_key)
        for item in post_to:
            params={"chat_id":item,"photo":banner,"caption":post,'reply_markup': json.dumps(reply_markup),'is_anonymous':False,"parse_mode":"html","disable_web_page_preview":True}
            res=requests.post(url = message_url, params = params) 
        return res.status_code