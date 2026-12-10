import math, os, urllib.request
OUT="/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_house_301841250_d63b09a/second_pass/sources"
P=[("07","se_alley_south_tail","B8ktzD5LMSv1Mc4z5vNelg",-306.4,369.3,-319.5,382.0),
   ("08","east_alley_se_corner","HpRVoXMjbyJhAVj2Gz4QfQ",-306.6,379.6,-319.0,385.0),
   ("09","east_alley_south_addition","Up8xKt83cpJG7O24AJiccg",-306.2,390.3,-318.0,389.0),
   ("10","east_alley_main_east","V0mRI_0HuMttjOKZBNjVag",-306.9,408.1,-317.0,406.0)]
for idx,lbl,pid,gx,gy,tx,ty in P:
    yaw=(math.degrees(math.atan2(tx-gx,ty-gy))+360)%360
    for tag,fov,pitch in (("wide",90,-16),("zoom",60,-14)):
        url=(f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={pid}&cb_client=maps_sv.tactile&w=1200&h=800&yaw={yaw:.1f}&pitch={pitch}&thumbfov={fov}")
        fn=f"gsv_{idx}_{lbl}_2017-08_{tag}.jpg"
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 PurdueMapResearch/2.0"})
        d=urllib.request.urlopen(req,timeout=25).read()
        open(os.path.join(OUT,fn),"wb").write(d)
        print(fn,len(d),round(yaw,1),url)
