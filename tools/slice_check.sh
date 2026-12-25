#!/bin/bash
# slice_check.sh OUTDIR FILE.3mf ...   slices every plate with Bambu Studio, 4 files at a time, and prints time, weight and warnings
BS=/Applications/BambuStudio.app/Contents/MacOS/BambuStudio; O=$1; shift; mkdir -p "$O"
one(){ n=$(basename "$1" .3mf); mkdir -p "$2/$n"; 
 for try in 1 2 3; do   # Bambu Studio sometimes deadlocks while starting its threads: stop it after 90 s and try again
  perl -e 'alarm 90; exec @ARGV' "$3" --debug 1 --slice 0 --export-3mf "$n.gcode.3mf" --outputdir "$2/$n" "$1" > "$2/$n/log.txt" 2>&1; e=$?; [ $e = 142 ] || break; echo "$n hung, attempt $try"; done
 unzip -p "$2/$n/$n.gcode.3mf" Metadata/slice_info.config 2>/dev/null | awk -v n="$n" -v e=$e -F'"' '/key="index"/{p=$4} /key="prediction"/{t=$4} /key="weight"/{w=$4} /<warning/{if($2!~/timelapse/)W=W" "$2} /<\/plate>/{printf "%-30s plate %s exit %s  %5.1f g  %4.1f h  warnings:%s\n",n,p,e,w,t/3600,(W?W:" none");W="";k=1} END{if(!k)print n" FAILED exit "e}'; }
export -f one; printf '%s\0' "$@" | xargs -0 -P 4 -I{} bash -c 'one "$1" "$2" "$3"' _ {} "$O" "$BS"
