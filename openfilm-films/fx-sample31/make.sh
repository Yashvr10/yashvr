#!/bin/bash
# Video 31's first minute as built (OpenFilm, no reel-maker) with the owner's effects added where a line calls for one:
# old TV around the Simpsons shot (6.10-14.33), rain on "the biggest failure she knew" (39.6-42.33),
# speed lines and the channel icon on "Here's the twist" (56.85-58.83). Frames come from ../reel-sample31/prep.sh and key.sh.
set -e
SRC=/home/user/yashvr/why-failure-is-a-privilege-1080p.mp4; K=../_styles/sfx/kit
ffmpeg -v error -y -t 66 -i $SRC -i fx/tv/f0001.png -stream_loop -1 -framerate 15 -i fx/rain/f%04d.png -framerate 15 -i fx/speed/f%04d.png -loop 1 -framerate 30 -t 66 -i fx/icon/f0001.png -i $K/whoosh-big.mp3 -i $K/whoosh.mp3 -filter_complex "
[0:v]split=2[a][b];[1:v]scale=1800:-2[tv];[b]scale=1140:641,pad=1920:1080:219:201:color=0x0b0b0b[bs];[bs][tv]overlay=60:34[tvc];
[a][tvc]overlay=enable='between(t,6.1,14.333)'[v1];
[2:v]scale=1920:1080,format=rgba,colorchannelmixer=aa=0.5,fade=in:st=39.6:d=0.4:alpha=1[rain];[v1][rain]overlay=enable='between(t,39.6,42.333)':shortest=0[v2];
[3:v]setpts=PTS+56.85/TB,scale=1920:1080[sp];[v2][sp]overlay=enable='between(t,56.85,58.3)':eof_action=pass[v3];
[4:v]scale=1100:-2,format=rgba[ic];[v3][ic]overlay=x=903:y='if(lt(t,57),1080,max(461,1080-(t-57)*2800))':eval=frame:enable='between(t,57,58.833)',format=yuv420p[v];
[0:a]afade=t=out:st=65.3:d=0.7[m];[5:a]adelay=56850|56850,volume=0.35[w1];[6:a]adelay=6050|6050,volume=0.3[w2];[m][w1][w2]amix=3:normalize=0:duration=first[au]" \
 -map "[v]" -map "[au]" -t 66 -c:v libx264 -crf 19 -preset slow -r 30 -c:a aac -b:a 192k -movflags +faststart failure-effects-sample.mp4
