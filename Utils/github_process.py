import urllib,json,requests
from PIL import Image, ImageDraw, ImageFont
from os import path
from datetime import datetime
from Utils.config import base_path,get_bot_key,read_file,write_file

def get_push_event(output):
    for item,val in enumerate(output['commits']):
        url=val['url'].replace('github.com','raw.githubusercontent.com').replace('/commit','')
        for item in val['modified']:
            if item.startswith('vanilla'):
                url+='/'+item
                file = urllib.request.urlopen(url)
                decoded_line=''
                for line in file:
                    decoded_line += line.decode("utf-8")
                json_get=json.loads(decoded_line)
                data_json=read_file("data.json")
                variant=json_get['response'][0]['variant']
                version=json_get['response'][0]['version']
                codename=json_get['response'][0]['codename']
                if variant=='Vanilla' and version!=data_json.get(codename,''):
                    json_get[codename]=version
                    status=telegram_update(json_get['response'][0])
                    if status==200:
                        write_file("data.json",json_get)    
    return 'Success'
    
def telegram_update(data):
        if data.get('codename') is not None:
            download_url='https://havoc-os.com/device#{}'.format(data.get("codename"))
        else:
            download_url='https://havoc-os.com/download' 
        post="<strong><u>Havoc-OS {} Official Update</u></strong>\n\n".format(data.get('version','4.x'))
        post+="<strong>Build Date: </strong>{}\n\n".format(str(datetime.utcnow().strftime("%d-%m-%Y")))
        post+="<strong>Device: </strong>{}\n\n".format(data.get('name','Unknown'))
        post+="<strong>Codename: </strong>{}\n\n".format(data.get('codename','Unknown'))
        post+="<strong>Maintainer: </strong>{}\n\n".format(data.get('maintainer','Unknown'))
        button=[[{'text':'Support Group','url':data.get('group','https://t.me/havoc_device')},
                 {'text':'Source Changelog','url':'https://havoc-os.com/changelog'}],
                 [{'text':'Download','url':download_url}]]
        reply_markup={"inline_keyboard":button}
        banner=get_banner(data)
        files = {'photo': open(banner, 'rb')}
        bot_key,post_to=get_bot_key()
        message_url='https://api.telegram.org/bot{}/sendPhoto'.format(bot_key)
        for item in post_to:
            params={"chat_id":item,"caption":post,'reply_markup': json.dumps(reply_markup),'is_anonymous':False,"parse_mode":"html","disable_web_page_preview":True}
            res=requests.post(url = message_url, params = params,files=files) 
        return res.status_code

def get_banner(data):
    if data['oem'].lower() in ('asus','gsi','lg','mi','motorola','oneplus','poco','realme','redmi','samsung','sony','xiaomi','zte','zuk'):
        image = Image.open(open(f"{base_path}oem_template/{data['oem'].lower()}.png", 'rb'))
    else:
        image = Image.open(open(f"{base_path}oem_template/pixel.png", 'rb'))
    banner = ImageDraw.Draw(image)
    font1 = ImageFont.truetype(r'\Product Sans Bold.ttf', 40)
    font2 = ImageFont.truetype(r'\Product Sans Regular.ttf', 35)
    font3 = ImageFont.truetype(r'\Product Sans Bold.ttf', 30)
    MAX_W, MAX_H = 750, 100
    (x, y) = (1150, 450)
    color = 'rgb(76, 76, 76)'
    current_h, pad = 200, 10
    a=0
    message = [f"{data['name']}",f"({data['codename']})",'','Maintained By',f"{data['maintainer']}"]
    
    banner.text((x, y), f"Version {data['version']}", fill=color, font=font3)
    for line in message:
        if a==0:
            font_now=font1
            a=1
        else:
            font_now=font2
            a=0
        w, h = banner.textsize(line, font=font_now)
        banner.text(((MAX_W - w) / 2, current_h), line,fill=color, font=font_now)

        current_h += h + pad

    # save the edited image
    image.save('havoc_banner.png')
    return f'{base_path}havoc_banner.png'

