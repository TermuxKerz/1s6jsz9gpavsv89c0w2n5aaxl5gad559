# Render di GitHub Actions (dari Termux)

    termux-setup-storage
    pkg install -y git gh unzip
    unzip ~/storage/downloads/mc_render.zip -d mc_render && cd mc_render
    gh auth login
    gh auth refresh -s workflow
    git config --global user.name Yamzzdev
    git config --global user.email EMAIL_GITHUB_LU
    git init -b main && git add . && git commit -m render
    gh repo create mc-render --private --source=. --push
    gh workflow run render.yml
    gh run watch
    gh run download -n video

Repo public: hapus `audio.m4a` sebelum commit, lalu gabung lagu di Termux:

    ffmpeg -i video.mp4 -i audio.m4a -c:v copy -c:a copy -shortest final.mp4

Kalau ada job gagal: `gh run rerun <id> --failed`.
