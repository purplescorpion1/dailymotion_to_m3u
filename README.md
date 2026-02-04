# Dailymotion to m3u
Export daily motion videos &amp; live streams to m3u file

## Requirements
Python <br>
requests module ```pip install requests```

## How to use
Change/add the channels you want to export in dailymotion.xml - see the examples already in the file <br>
Add in channel logos, epg etc if required <br>
<br>
python dailymotion_to_m3u.py or python3 dailymotion_to_m3u.py depending on your OS <br>
<br>
Load the outputted dailymotion.m3u to you client <br>
<br>
Run the script each time stream URLs expire to refresh the stream URLs within the m3u file
