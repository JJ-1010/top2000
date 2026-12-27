import os
import pandas as pd
import json
import matplotlib.pyplot as plt

def parse_query():
    #data in folder is from spotify (api response) using browser network tools
    p=os.getcwd()+'/'
    
    data=[]
    for file in os.listdir(p):
        with open(p+file,encoding='utf-8') as f:
            l=f.read()
            
        js=json.loads(l)['data'].get('playlistV2',{}).get('content')
        
        if(not js):
            print('no')
            continue
        
        pos=js['pagingInfo']['offset']
        for song in js['items']:
            pos+=1
            songdata=song['itemV2']['data']
            art=songdata['artists']['items'][0]['profile']['name']
            name=songdata['name']
            dur=songdata['trackDuration']['totalMilliseconds']
            data+=[[name,art,dur,pos]]
            
    df=pd.DataFrame(data)
    df.columns=['name','artist','duration','pos']
    df=df.drop_duplicates(keep='first')
    df=df.sort_values('pos')
    df.index=df.pos
    
    #plotje
    plt.plot(df.duration.rolling(100,center=True).mean().values/1000/60)
    plt.ylabel('duration (min)')
    plt.grid()
    
    #messy fixes time spacing
    dfd=df.duration.sum()
    days=dfd/1e3/3600//24
    hours=dfd/1e3//3600%24
    mins=dfd/1e3/60%60
    print(days,hours,mins)
    
    spacing=7*24*3600*1e3-dfd
    spacing1=spacing/1999
    spacing1=(df.duration/dfd*spacing).values
    
    df['duration2']=df.duration+spacing1
    df.loc[2000,'duration2']=df.loc[2000,'duration2']-spacing1[-1]#+1e3*60
    df['duration2']=df.duration2[::-1].cumsum()[::-1]
    
    df['st']=pd.to_datetime(df.duration2/1e3,unit="s", origin=pd.Timestamp("2026-12-25"))
    df.st=df.st.shift(-1)
    df.loc[2000,'st']=pd.Timestamp("2026-12-25")
    df.st=df.st.dt.strftime('%Y-%m-%d %H:%M:%S')
    
    df=df[['name','artist','duration','st']]
    df.columns=['name','artist','duration','estimated start time']
    
    df.duration=(df.duration/1000).round().astype(int)
    
    df.to_excel(p+"NPORADIO2TOP2000-2026-edit.xlsx")
    df.to_html(p+"NPORADIO2TOP2000-2026-edit.html")
    return
