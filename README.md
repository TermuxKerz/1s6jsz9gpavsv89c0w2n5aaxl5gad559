# Render 120 fps di GitHub Actions (dari Termux)

    termux-setup-storage
    pkg install -y git gh unzip
    unzip ~/storage/downloads/mc_kota_120fps.zip -d kota && cd kota
    git clone https://github.com/TermuxKerz/NgapainSihJirBelajarrepo ../liriksrc
    cp ../liriksrc/lirik-wordsync.txt .
    gh auth login && gh auth refresh -s workflow
    git config --global user.name Yamzzdev
    git config --global user.email EMAIL_GITHUB_LU
    git init -b main && git add . && git commit -m render
    gh repo create kota-render --public --source=. --push
    gh workflow run render.yml
    gh run watch
    gh run download -n video

Repo public = menit Actions gratis. Repo private kemungkinan besar habis kuota (2.000 menit).
Kalau public, hapus `audio.m4a` sebelum commit, lalu gabung di Termux:

    ffmpeg -i video.mp4 -i audio.m4a -c:v copy -c:a copy -shortest final.mp4

Job gagal: `gh run rerun <id> --failed`
