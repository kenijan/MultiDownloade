import os

class YouTubeDownloader:
    # RGB color helper
    def rgb(self, r, g, b, text):
        return f"\033[38;2;{r};{g};{b}m{text}\033[0m"

    def main(self):
        print(self.rgb(255, 165, 0, "🎥 YouTube Audio/Video Downloader using yt-dlp"))
        print(self.rgb(0, 255, 255, "🔗 Enter YouTube URLs one by one."))
        print(self.rgb(255, 255, 0, "   Type 'end' or press Enter on empty line to finish.\n"))

        # Collect URLs one by one
        self.urls = []
        while True:
            url = input(self.rgb(255, 255, 255, "👉 URL: ")).strip()
            if url.lower() == "end" or url == "":
                break
            self.urls.append(url)

        if not self.urls:
            print(self.rgb(255, 0, 0, "❌ No URLs entered. Exiting."))
            return

        # Ask for download type
        print(self.rgb(255, 255, 0, "\nSelect download type:"))
        print(self.rgb(0, 255, 128, " [1] Audio (MP3)"))
        print(self.rgb(0, 128, 255, " [2] Video (MP4)"))
        self.choice = input(self.rgb(255, 255, 255, "👉 Enter your choice (1 or 2): ")).strip()

        # Ask for download folder
        print(self.rgb(0, 255, 255, "\n📂 Enter download folder (press Enter for default './Download'):"))
        self.download_folder = input(self.rgb(255, 255, 255, "👉 Folder: ")).strip()
        if not self.download_folder:
            self.download_folder = "Download"

        # Create folder if it doesn’t exist
        if not os.path.exists(self.download_folder):
            os.makedirs(self.download_folder)

        self.process()

    def process(self):
        for i, url in enumerate(self.urls, start=1):
            if self.choice == '1':
                print(self.rgb(0, 255, 128, f"\n🎧 Downloading audio (MP3) [{i}/{len(self.urls)}] from: {url}"))
                #os.system(f'yt-dlp --extract-audio --audio-format mp3 -o "{self.download_folder}/%(title)s.%(ext)s" "{url}"')
                os.system(f'yt-dlp --js-runtimes node --extract-audio --audio-format mp3 -o "{self.download_folder}/%(title)s.%(ext)s" "{url}"')
            elif self.choice == '2':
                print(self.rgb(0, 128, 255, f"\n🎬 Downloading video (MP4) [{i}/{len(self.urls)}] from: {url}"))
                #os.system(f'yt-dlp -f "bv*+ba/best" --merge-output-format mp4 -o "{self.download_folder}/%(title)s.%(ext)s" "{url}"')
                os.system(f'yt-dlp --js-runtimes node -f "bv*+ba/best" --merge-output-format mp4 -o "{self.download_folder}/%(title)s.%(ext)s" "{url}"')
            else:
                print(self.rgb(255, 0, 0, "❌ Invalid choice. Please select 1 or 2."))
                break

if __name__ == "__main__":
    app = YouTubeDownloader()
    app.main()
