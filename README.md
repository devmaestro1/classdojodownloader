# CLASSDOJO DOWNLOADER

This script downloads all the videos and pictures from your ClassDojo timeline and puts
them in a neatly organised set of folders ordered by date and with a description. The 
script also creates a "desc.txt" file to give more information based on the Dojo comment info.

Credit to https://gist.github.com/dedy-purwanto for the base inspiration for this code

## How to use:
- Log into ClassDojo using a Chrome-based web browser (or any other browser where you can view session cookies).
- Right-click in the browser window and click "*Inspect*"
- Go to the "*Application*" tab and then click on the "*Cookies*" section in the tree explorer
- Find the session keys "*dojo_log_session_id*", "*dojo_login.sid*" and "*dojo_home_login.sid*". These cookie values are required to make the script work.
- You can input these session keys by copying and pasting them into the script itself under the "*DEFAULT_SESSION_COOKIES*" variable.
- Alternatively, you can execute the command:

  `python download_dojo.py --cookies "dojo_log_session_id=INSERTVALUEHERE;dojo_login.sid=INSERTVALUEHERE;dojo_home_login.sid=INSERTVALUEHERE"`

  For example:
  
   `python download_dojo.py --cookies "dojo_log_session_id=1e594c95-55a1-6c6c-1b85-14b694ca18de;dojo_login.sid=s%2DHO09333PV.Z4nsFhnwnkkwuu%2Ba3%2GHHAOo;dojo_home_login.sid=s:vxCCCCmrAX3kyNUZLB9C1OhY1zVqgshPV.YsnsFmea34ZGOQDFFx2xM+a3+EWCmKjoTWD"`

Once the script has completed, you will have all your content in the "*(scriptdir)/classdojo*" folder which will contain multiple folders with your ClassDojo timeline.

## Trouble-shooting:
- If the "python" command does not work, you will need to install it first. Python is available for most platforms including Windows, MacOS and Linux
- If you have issues when executing, make sure you can access the URL https://home.classdojo.com/api/storyFeed?includePrivate=true in your browser
- If you are getting "unauthorized" errors, this likely means you haven't copied your session cookie value correctly. Make sure you select the value fully using CTRL-A and copying with CTRL-C.
