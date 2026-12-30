set -e
D=($(python3 -c "import json;print(*json.load(open('durs.json')))"))
IN=""; for i in 0 1 2 3 4 5 6 7 8; do IN="$IN -i s$i.mp4"; done
F=""; prev="0:v"; off=0
for i in 1 2 3 4 5 6 7 8; do
  off=$(python3 -c "print(round($off+${D[$((i-1))]}-0.5,3))")
  F="$F[$prev][$i:v]xfade=transition=fade:duration=0.5:offset=$off[v$i];"; prev="v$i"
done
F="$F[$prev]ass=cap.ass,drawtext=fontfile=/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf:text='AI yordamida yaratilgan':fontsize=34:fontcolor=white@0.75:x=(w-tw)/2:y=h-120[vo];[9:a]volume=0.2[ao]"
ffmpeg -v error -y $IN -i music.wav -filter_complex "$F" -map "[vo]" -map "[ao]" -t 43 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 -g 30 -c:a aac -b:a 128k -movflags +faststart nomix.mp4
