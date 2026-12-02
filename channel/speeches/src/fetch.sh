# Downloads every queue.txt entry not yet in clips/ (with sound), slowly: Instagram rate-limits anonymous requests.
# Re-reads the queue each round, so new lines can be appended while it runs. Up to 8 rounds.
cd "$(dirname "$0")/../clips"
for r in 1 2 3 4 5 6 7 8; do
  miss=0
  while read n id; do
    [ -z "$n" ] && continue; [ -f $n.mp4 ] && continue
    timeout 180 yt-dlp -q --no-warnings -o "$n.%(ext)s" "https://www.instagram.com/$id/" >/dev/null 2>&1 < /dev/null
    [ -f $n.mp4 ] && echo "got $n" || miss=$((miss+1))
    sleep 20
  done < ../src/queue.txt
  echo "round $r: $miss missing"; [ $miss -eq 0 ] && break; sleep 300
done
