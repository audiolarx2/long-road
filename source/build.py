src=open('src.html').read().replace('/*ROUTE*/',open('route.js').read()+'\n'+open('../rigs/rigs.js').read())
open('artifact.html','w').write(src)
head='''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Long Road">
<meta name="theme-color" content="#111613">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="manifest" href="manifest.webmanifest">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>
</head><body>
'''
import os
os.makedirs('site',exist_ok=True)
open('site/index.html','w').write(head+src+'\n</body></html>\n')
