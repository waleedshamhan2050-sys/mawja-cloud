# وسائط التجربة المقاسة

نسخ التجربة (الأصلية 3.38 ميجا، خفيفة 360 بحجم 855 كيلوبايت، أخف 144 بحجم 451 كيلوبايت، صوت فقط 293 كيلوبايت، وأربع لقطات) مستضافة على رابط التجربة الحية:

https://mawja-cloud-demo.vercel.app/

ويمكن إعادة توليدها من أي فيديو بـ FFmpeg:

```bash
ffmpeg -i input.mp4 -vf scale=-2:360 -c:v libx264 -preset ultrafast -c:a aac light-360.mp4
ffmpeg -i input.mp4 -vf scale=-2:144 -c:v libx264 -preset ultrafast -c:a aac light-144.mp4
ffmpeg -i input.mp4 -vn -c:a libmp3lame -b:a 48k audio-only.mp3
ffmpeg -i input.mp4 -ss 12 -frames:v 1 thumb-12.jpg
```
