"""Build Bailey Hall R05 from exact R01 and the previously unbuilt R04 exterior parts."""
import hashlib
import os
import sys

HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
BID="massing_ralph_bettye_bailey_hall_406c4db"
SOURCE=os.path.join(HERE,"source_r01.blend")
ASSET=os.path.join(HERE,BID+".blend")
SOURCE_SHA="852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452"
SUFFIX="_r05"
for part in ("geom","part2","part3","part4"):
    path=os.path.join(HERE,part+".py")
    with open(path,encoding="utf-8") as handle:
        exec(compile(handle.read(),path,"exec"),globals())
if __name__=="__main__":
    main()
