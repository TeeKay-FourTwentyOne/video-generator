on run argv
    set inputPath to item 1 of argv
    set outputPath to item 2 of argv
    with timeout of 600 seconds
        tell application "Keynote"
            set filmDocument to open (POSIX file inputPath)
            set imageCount to count of slides of filmDocument
            export filmDocument to (POSIX file outputPath) as PDF with properties {all stages:false, skipped slides:false, slide numbers:false, borders:false, include comments:false}
            close filmDocument saving no
            return imageCount
        end tell
    end timeout
end run
