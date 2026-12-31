import re
s=open('src/index.ml.html',encoding='utf8').read()
# --- specials (context with ASCII) ---
sp=[
('"ഈ ഫോണിൽ/ബ്രൗസറിൽ notification പറ്റില്ല. Chrome-ൽ തുറക്കൂ."','"Notifications are not supported on this phone/browser. Open in Chrome."'),
('"Notification ബ്ലോക്ക് ആണ്. Chrome settings-ൽ ഈ സൈറ്റിന് Allow കൊടുക്കൂ."','"Notifications are blocked. Allow this site in Chrome settings."'),
('🔒 പുതിയ വേർഷൻ പ്ലെയറിലേക്ക് വരുന്നു. ഇപ്പോൾ കാണുന്നത് പഴയതാണ്. എത്തിയാൽ കൺഫേം ചെയ്യാം.','🔒 The new version is on its way to the player. What you see now is the old one. You can confirm when it arrives.'),
('Full video തയ്യാറാകുന്നു','Full video is being prepared'),
('നിങ്ങൾ ചേർക്കേണ്ടവ (','You need to add ('),
('(വേണമെങ്കിൽ)','(optional)'),

(r'#\$\{(\w+)\} എന്ന നമ്പർ "\$\{dup\.title\}" എന്ന വീഡിയോക്ക് ഉണ്ട്\. എന്നാലും ഇതിനും ഇടണോ\?', r'Number #${\1} is already used by "${dup.title}". Use it for this one too?'),
('Drive-ലെ വീഡിയോ ഫയലിന് ഇട്ട അതേ നമ്പർ ചേർക്കുക.','Use the same number as on the video file in Drive.'),
('Drive-ലെ വീഡിയോ','Video in Drive'),
('Username അല്ലെങ്കിൽ password തെറ്റാണ്','Wrong username or password'),
('"വീഡിയോ "+tfmt(+sk.dataset.seek)+"-ലേക്ക് പോയി"','"Jumped to "+tfmt(+sk.dataset.seek)'),
('`✔ ${dmy(day)}-ലേക്ക് ചേർത്തു`','`✔ Added to ${dmy(day)}`'),
('⚠️ 2 ദിവസത്തിൽ കൂടുതൽ അനങ്ങാത്തവ (','⚠️ No movement for 2+ days ('),
('🔥 ${streak} ദിവസം തുടർച്ചയായി','🔥 ${streak}-day streak'),
('🔥 ${r.streak} ദിവസം തുടർച്ചയായി എല്ലാം തീർത്തു','🔥 ${r.streak}-day streak, all done'),
('${tot-dn} എണ്ണം കൂടി','${tot-dn} more'),
('"തുടക്കം "+tfmt(PLY.cut)+" · അവസാനം എത്തുമ്പോൾ ✂ അമർത്തുക"','"Start "+tfmt(PLY.cut)+" · press ✂ at the end"'),
('`✂ ${tfmt(a)}–${tfmt(e)} നീക്കണം`','`✂ ${tfmt(a)}–${tfmt(e)} remove`'),
('["തി","ചൊ","ബു","വ്യാ","വെ","ശ","ഞാ"]','["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]'),
('toLocaleDateString("ml-IN"','toLocaleDateString("en-US"'),
('<html lang="ml">','<html lang="en">'),
('placeholder="ഇവിടെ എഴുതൂ...&#10;&#10;ആദ്യ വരി വിഷയം ആകും.&#10;ലിങ്ക് paste ചെയ്താൽ അത് ലിങ്ക് ആയി എടുക്കും.&#10;ബാക്കി എല്ലാം നോട്ട്സ്."','placeholder="Write here...&#10;&#10;The first line is the topic.&#10;A pasted link is taken as the link.&#10;Everything else is notes."'),
('sender===me.user_id?"നിങ്ങൾ"','sender===me.user_id?"You"'),
('${PL[platOf(p.link)][1]} ലിങ്ക് കിട്ടി','${PL[platOf(p.link)][1]} link found'),
]
for a,b in sp:
    if a.startswith('#\\$'): s,n=re.subn(a,b,s)
    else: n=s.count(a); s=s.replace(a,b)
    print(n,a[:40])
D={}
def add(t):
    for l in t.strip().split('\n'):
        if '=>' in l:
            a,b=l.split('=>',1); D[a.strip()]=b.strip()
add('''
ഓരോ മാറ്റവും ഓരോ വരിയിൽ => One change per line
തിരുത്തുക => Edit
പ്ലാൻ => Planned
പ്രിപ്പയർ ആയി => Prepared
റെക്കോർഡ് ചെയ്തു => Recorded
ചോദിച്ചത് => Asked
ബട്ടൺ ക്രമം => Button order

തമ്പ്നെയിലിൽ വരേണ്ട കണ്ടന്റ് => Content for the thumbnail
തമ്പ്നെയിൽ കണ്ടന്റ് => Thumbnail content
തമ്പ്നെയിൽ ഫോട്ടോ & SEO => Thumbnail photo & SEO
തമ്പ്നെയിൽ & SEO => Thumbnail & SEO
തമ്പ്നെയിൽ ആഡ് ചെയ്യണ്ടേ? => Add a thumbnail?
തമ്പ്നെയിൽ ഒന്നും കൊടുത്തിട്ടില്ല. => No thumbnail added yet.
തമ്പ്നെയിൽ ചേർക്കാം => Add thumbnail
തമ്പ്നെയിൽ ഇട്ടു => Thumbnail added
ഈ തമ്പ്നെയിൽ കളയണോ? => Remove this thumbnail?
എഡിറ്റർ: തമ്പ്നെയിൽ, SEO, FB വീഡിയോ => Editor: thumbnail, SEO, FB video
തമ്പ്നെയിൽ => Thumbnail
സേവ് ചെയ്തു => Saved
സേവ് ചെയ്യുക => Save
സേവ് both save => Save both save
സേവ് അമർത്തുക => press Save
സേവ് => Save
സേവ് ആയില്ല => not saved
വീഡിയോ നമ്പർ: => Video number:
വീഡിയോ നമ്പർ (അടുത്തത്, മാറ്റാം) => Video number (next, editable)
വീഡിയോ നമ്പർ => Video number
വീഡിയോ വിവരങ്ങൾ => Video details
വീഡിയോ ലോഡ് ആയില്ല => Video failed to load
വീഡിയോ കണ്ടന്റ് => video content
വീഡിയോ കാണുക => Watch video
വീഡിയോ തിരുത്തുക => Edit video
വീഡിയോക്കുള്ള കണ്ടന്റ് => Content for the video
വീഡിയോ => Video
പേര് എഴുതൂ => Enter a name
പേര് => Name
ചേർക്കുക (ഐഡിയ / ലിങ്ക്) => Add (idea / link)
ചേർക്കുക => Add
ചേർത്തത് => Added
ചേർത്തു => Added
മാറ്റുക => Change
മാറ്റം പറയുക => Request changes
മാറ്റം എഴുതൂ => Write the changes
മാറ്റം => changes
മാറ്റി => changed
കാരൗസൽ ചേർത്തു => Carousel added
പുതിയ കാരൗസൽ ചേർക്കുക => Add new carousel
പുതിയ കാരൗസൽ => New carousel
ഈ കാരൗസൽ ഡിലീറ്റ് ചെയ്യണോ? => Delete this carousel?
ഈ പോസ്റ്റ് ഡിലീറ്റ് ചെയ്യണോ? => Delete this post?
ചിത്രം സേവ് / ഷെയർ ചെയ്യുക => Save / share image
ടെക്സ്റ്റ് കോപ്പി ചെയ്യുക => Copy text
ചിത്രം വരയ്ക്കാൻ പറ്റിയില്ല. പുതുക്കി നോക്കൂ => Could not draw the image. Please refresh
കോപ്പി ആയില്ല => Copy failed
കോപ്പി ചെയ്തു => Copied
FB പോസ്റ്റ് => FB Post
രാവിലെ => Morning
രാത്രി => Night
കാരൗസൽ => Carousel
ഡോക്ടറുടെ നിർദ്ദേശം => Doctor's instructions
ഡോക്ടറുടെ കൺഫേം => Doctor's confirmation
ഡോക്ടർ ഇതുവരെ കൺഫേം ചെയ്തിട്ടില്ല => The doctor has not confirmed yet
ഡോക്ടറെ notification വഴി അറിയിക്കും (രാവിലെ 9 മണി) => The doctor will be notified (9 AM)
ഡോക്ടർ => Doctor
അപ്‌ലോഡർക്ക് അയച്ചു => Sent to uploader
അപ്‌ലോഡറിന് അയച്ചു => Sent to uploader
നേരിട്ട് അപ്‌ലോഡർക്ക് അയക്കുക => Send directly to uploader
കൺഫേം ചെയ്ത് അപ്‌ലോഡർക്ക് അയക്കുക => Confirm and send to uploader
എഡിറ്റർ വേണ്ട, നേരിട്ട് അപ്‌ലോഡർക്ക് അയക്കുക => No editor needed, send directly to uploader
അപ്‌ലോഡർ: => Uploader:
അപ്‌ലോഡർ => Uploader
അപ്‌ലോഡ് തുടങ്ങിക്കഴിഞ്ഞു => Upload already started
ഇത് അപ്‌ലോഡിന് റെഡിയായിട്ടില്ല => This is not ready for upload
അപ്‌ലോഡ് ചെയ്യാൻ => Ready to upload
അപ്‌ലോഡ് ചെയ്യുന്നു => Uploading
അപ്‌ലോഡ് കഴിഞ്ഞ് 7 ദിവസം കഴിഞ്ഞാൽ ഇവ ഓട്ടോമാറ്റിക് ആയി മായും => These are removed automatically 7 days after upload
അപ്‌ലോഡ് => Upload
ഇന്ന് അപ്‌ലോഡ് ചെയ്യാനുള്ളത് => To upload today
ഇന്ന് പോസ്റ്റ് ചെയ്യാൻ => Post today
ഇന്ന് എഡിറ്റർക്ക് ജോലി ഇല്ല => No tasks for the editor today
ഇന്നത്തെ ജോലി മുഴുവൻ തീർത്തു! => All of today's work is done!
ഇന്നത്തെ ജോലി => Today's tasks
ഇന്നത്തേത് ഇല്ല => None for today
ഇന്ന് => Today
എഡിറ്ററുടെ ഇന്നത്തെ ജോലി => Editor's tasks today
എഡിറ്ററുടെ ഡ്യൂട്ടികൾ => Editor duties
എഡിറ്റർക്കുള്ള നിർദ്ദേശം ചേർക്കുക => Add instructions for the editor
എഡിറ്റർക്കുള്ള വിവരങ്ങൾ => Info for the editor
എഡിറ്റർക്ക് അയച്ചു => Sent to editor
എഡിറ്റർക്ക് അയക്കുക => Send to editor
എഡിറ്റർ എഡിറ്റ് ചെയ്യുന്നു => Editor is editing
എഡിറ്റർ => Editor
എഡിറ്റിംഗ് തുടങ്ങുക => Start editing
എഡിറ്റിംഗ് തുടങ്ങിയിട്ടില്ല => Editing not started
എഡിറ്റിംഗിലേക്ക് തിരിച്ചയക്കുക => Send back to editing
ഈ വീഡിയോയുടെ എഡിറ്റിംഗ് തുടങ്ങിയിട്ടില്ല => Editing of this video has not started
എഡിറ്റിംഗ് => Editing
എഡിറ്റ് ചെയ്ത വീഡിയോ ഇതുവരെ വന്നിട്ടില്ല => The edited video has not arrived yet
പുതിയ എഡിറ്റ് ചെയ്ത വീഡിയോ വന്നു => New edited video arrived
എഡിറ്റ് ചെയ്ത വീഡിയോ => Edited video
ഡിസ്കഷനിലേക്ക് അയക്കുക => Send to review
ഡിസ്കഷനിൽ => In review
ഡിസ്കഷൻ => Review
"പുതിയത്" ആക്കി മാറ്റുക => Move back to "New"
പുതിയത് ചേർക്കുക => Add new
പുതിയത് => New
പുതിയ വീഡിയോ / റീൽ => New video / reel
പുതിയ വേർഷൻ => New version
പുതിയ പണി ഫോണിൽ അറിയാൻ => Get new-task alerts on your phone
പുതിയ ആൾ => New member
പുതിയ ഡ്യൂട്ടി => New duty
പുതിയ Password => New password
റിഫ്രഷ് ചെയ്യുന്നു => refreshing
പുതുക്കുക => Refresh
കൺഫേം തിരിച്ചെടുക്കുക => Withdraw confirmation
കൺഫേം ആയി. Full video വന്നാൽ അപ്‌ലോഡർക്ക് പോകും => Confirmed. It goes to the uploader when the full video is ready
കൺഫേം ചെയ്യാൻ => To confirm
കൺഫേം => Confirm
ഇത് കൺഫേം ചെയ്തതാണ് => This is already confirmed
വേണ്ട, കൺഫേം ചെയ്യൂ => No, just confirm
ഉറപ്പാണോ? ഒന്നുകൂടി അമർത്തുക => Sure? Press once more
ഒന്നുകൂടി അമർത്തുക => press once more
ഉറപ്പാണോ? => Are you sure?
ഒന്നുമില്ല => Nothing here
ഓൺ ആക്കുക => Turn on
ഓൺ ആക്കാൻ പറ്റിയില്ല => Could not turn on
ഓൺ ആയി => On
ലോഗിൻ ഓഫ് ആക്കുക => Disable login
വീണ്ടും ഓൺ ആക്കുക => Enable again
ഓക്കെ => OK
ഇത് തിരിച്ച് മാറ്റണോ? => Undo this?
തിരിച്ച് മാറ്റണോ? => Undo this?
ഈ ടിക്ക് മാറ്റണോ? => Remove this tick?
ഈ മാറ്റം ഒഴിവാക്കണോ? => Remove this change?
ഒഴിവാക്കണോ? => Remove?
ഒഴിവാക്കുക => Cancel
ലിങ്ക് ഇല്ലാതെ സേവ് ചെയ്യണോ? => Save without a link?
ലിങ്ക് തനിയെ വന്നില്ലെങ്കിൽ മുകളിലെ ഫയൽ തൊടുക, അല്ലെങ്കിൽ പേസ്റ്റ് ചെയ്യുക => If the link does not appear by itself, tap a file above or paste it
ലിങ്ക് => Link
ഇത് കളയണോ? => Remove this?
കളയുക => Remove
ഡിലീറ്റ് => Delete
ചെയ്യണോ? => ?
തുറക്കാൻ പറ്റിയില്ല => Could not open
തുറക്കുക => Open
കാണിക്കുക => Show
⬇ താഴേക്ക് => ⬇ Move down
⬆ മുകളിലേക്ക് => ⬆ Move up
കാണുക => View
ചെറുതാക്കുക => Minimize
അയക്കുന്നു… => Sending…
അയക്കുക => Send
അയച്ചു => Sent
സ്ക്രീൻഷോട്ട് => Screenshot
ആയില്ല => failed
ഐഡിയ => Idea
ഫുൾ സ്ക്രീൻ => Full screen
കൺഫേം കാത്ത് 24 മണിക്കൂർ കഴിഞ്ഞു => Waiting for your confirmation for over 24 hours
റെഡിയല്ല, പകരം => has none ready, used instead
ഇതുവരെ കൺഫേം ആയിട്ടില്ല => Not confirmed yet
FB വീഡിയോ => FB video
📔 ഡയറിയിൽ തുറക്കുക => 📔 Open in diary
📋 ഡയറി ലിസ്റ്റ് => 📋 Diary list
തിരയുക… => Search…
ഇന്ന് വരെ => Until today
ദിവസം ഒഴിഞ്ഞത് => days empty
ഓണർ ചേർക്കും => Owner will add
ഓണറോട് => Ask owner
ഇനം => Type
റോൾ => Role
നെറ്റ് കണക്ഷൻ ഇല്ല => No internet connection
ഇത് ചെയ്യാൻ പറ്റില്ല. Refresh ചെയ്യൂ. => Not allowed. Please refresh.
ഈ അക്കൗണ്ട് ഓഫ് ആണ്. Admin-നോട് ചോദിക്കൂ. => This account is off. Ask the admin.
ആദ്യ സെറ്റപ്പ് · Admin => First setup · Admin
തുടങ്ങാം => Get started
ഡ്യൂട്ടികൾ സെറ്റ് ചെയ്യുക => Set up duties
ഡ്യൂട്ടികൾ & എണ്ണം => Duties & counts
ചിത്രങ്ങൾ (ക്രമത്തിൽ തിരഞ്ഞെടുക്കുക) => Images (select in order)
ചിത്രങ്ങൾ തിരഞ്ഞെടുക്കൂ => Select images
ചിത്രങ്ങൾ എടുക്കുന്നു… => Loading images…
ചിത്രങ്ങളും സേവ് / ഷെയർ ചെയ്യുക => images: save / share
ചിത്രങ്ങൾ => images
പരമാവധി 20 ചിത്രങ്ങൾ => Maximum 20 images
ഉദാ: പ്രമേഹം നിയന്ത്രിക്കാൻ 5 വഴികൾ => e.g. 5 ways to control diabetes
പോസ്റ്റ് ചെയ്യേണ്ട ദിവസം => Day to post
ഉദാ: 125 => e.g. 125
ഉദാ: സ്റ്റോറി പോസ്റ്റർ => e.g. Story poster
ഉദാ: പ്രോസ്റ്റേറ്റ് വീക്കം => e.g. Prostate enlargement
ഉദാ: വലിയ അക്ഷരത്തിൽ: ഈ 3 ലക്ഷണങ്ങൾ ശ്രദ്ധിക്കൂ => e.g. In big letters: Watch for these 3 symptoms
ഉദാ: Dr. Fathima Sahla => e.g. Dr. Fathima Sahla
നമ്പർ സേവ് ആയില്ല: => Number not saved:
നിർദ്ദേശം സേവ് ആയില്ല: => Instructions not saved:
നമ്പർ => Number
ഇട്ടിട്ടില്ല => not added
ഇതുവരെ ഇട്ടിട്ടില്ല => Not added yet
ഒന്നും എഴുതിയിട്ടില്ല => Nothing written
ഫോട്ടോ വായിക്കാൻ പറ്റിയില്ല => Could not read the photo
പറ്റിയില്ല => failed
മിനിറ്റ് => min
മണിക്കൂർ => h
ദിവസം => d
ഇപ്പോൾ ചേർക്കുക => Add now
ഒരെണ്ണം കൂടി കഴിഞ്ഞു! => One more done!
അടിപൊളി! => Awesome!
സൂപ്പർ വർക്ക്! => Super work!
കിടിലൻ! => Great!
നന്നായി ചെയ്തു! => Well done!
ഗംഭീരം! => Excellent!
എല്ലാം കഴിഞ്ഞു! => All done!
തൊട്ടാൽ അടയും => Tap to close
കഴിഞ്ഞു => done
ഓരോ ഡ്യൂട്ടിയും ഒരു ദിവസം എത്ര എണ്ണം എന്ന് സെറ്റ് ചെയ്യൂ. പെൻഡിങ് വർക്കിൽ നിന്ന് പഴയത് ആദ്യം എന്ന ക്രമത്തിൽ ആപ്പ് തനിയെ എടുത്ത് ടാസ്ക് ആക്കും. => Set how many of each duty per day. The app picks the oldest pending work first and turns it into tasks.
പെൻഡിങ് വർക്കിൽ നിന്ന് എടുക്കേണ്ടത് => Take from pending work
പൊതുവായത് (വീഡിയോ ഇല്ല) => General (no video)
പെൻഡിങ് റീൽ എഡിറ്റ് => Pending reel edit
പെൻഡിങ് ലോങ് വീഡിയോ എഡിറ്റ് => Pending long video edit
റീൽ തമ്പ്നെയിൽ & SEO => Reel thumbnail & SEO
ലോങ് വീഡിയോ തമ്പ്നെയിൽ & SEO => Long video thumbnail & SEO
പെൻഡിങ് => pending
ജോലികൾ => Tasks
ജോലി => Task
ഡയറി => Diary
ഹോം => Home
വൈകി => Late
റീൽ => Reel
ലോങ് വീഡിയോ => Long video
ലോങ് => Long
ഷോർട്ട് => Reel
റോ അയച്ചില്ല => No raw sent
റിവ്യൂ => Review
എല്ലാം => All
റെഡിയായത് ഇല്ല => Nothing ready
ഡ്രൈവിൽ ഈ പേരിൽ തന്നെ ഫയൽ ഇടുക => Put the file in Drive with exactly this name
ഫോൾഡർ തുറന്ന് അപ്‌ലോഡ് ചെയ്യുക => Open folder and upload
ഫയൽ തനിയെ തിരഞ്ഞെടുത്തു: => File auto-selected:
തിരഞ്ഞെടുത്തു. സേവ് അമർത്തുക => Selected. Press Save
ഈ പേരിൽ തന്നെ വീഡിയോ സേവ് ചെയ്യൂ => Save the video with exactly this name
ഫയൽ എവിടെ? (രണ്ടും തിരഞ്ഞെടുക്കാം) => Where is the file? (can pick both)
ഇതേ പേരിൽ ഒരു വീഡിയോ ഉണ്ട്. എന്നാലും ചേർക്കണോ? => A video with this name exists. Add anyway?
ഈ വീഡിയോയുടെ ചെറിയ പ്ലേ കോപ്പി ഇതുവരെ തയ്യാറായിട്ടില്ല (ലാപ്ടോപ് ഓൺ ആണെങ്കിൽ കുറച്ച് കഴിഞ്ഞ് വരും). അതുവരെ സമയം കൈകൊണ്ട് എഴുതുക (ഉദാ: => The small play copy of this video is not ready yet (it arrives shortly if the laptop is on). Until then type the time by hand (e.g.
ഈ വീഡിയോയുടെ Claude ചാറ്റ് ലിങ്ക് സേവ് ആയിട്ടില്ല => The Claude chat link of this video is not saved yet
ഈ വീഡിയോയുടെ Claude ചാറ്റ് ലിങ്ക് => Claude chat link of this video
Claude ചാറ്റ് ലിങ്ക് ഒട്ടിക്കൂ => Paste the Claude chat link
ചാറ്റ് ലിങ്ക് ഒട്ടിക്കൂ => Paste the chat link
ചർച്ച ഇവിടെ തുടങ്ങാം => Start the discussion here
ചർച്ച => Chats
ചാറ്റ് => chat
മായ്ച്ചു => removed
പുറകോട്ട് => Back
ടൈംലൈൻ => Timeline
നീക്കേണ്ട ഭാഗം: തുടക്കം/അവസാനം => Part to remove: start/end
ഇപ്പോഴത്തെ സമയം ചാറ്റിൽ ചേർക്കുക => Add current time to chat
പ്ലേ അമർത്തുക => Press play
തുടക്കം => Start
അവസാനം എത്തുമ്പോൾ => at the end
അമർത്തുക => press
നീക്കണം => remove
പ്ലെയർ ഇല്ല => No player
ലോഡ് ആകുന്നു… => Loading…
റെക്കോർഡിംഗ് => Recording
മെസ്സേജ്… => Message…
വോയിസ് => Voice
മൈക്ക് അനുമതി കിട്ടിയില്ല => Microphone permission denied
ഈ ഫോണിൽ വോയിസ് റെക്കോർഡ് ചെയ്യാൻ പറ്റില്ല => Voice recording is not supported on this phone
അടയ്ക്കുക => Close
ശരി => OK
അല്ലെങ്കിൽ password തെറ്റാണ് => or wrong password
ക്യാപ്ഷൻ => Caption
തമ്പ്നെയിൽ => Thumbnail
ഒന്നുമില്ല => Nothing here
ട്രാക്കറിൽ ചേർത്തു => Added to tracker
ട്രാക്കറിൽ ചേർക്കുക (റെക്കോർഡ് ചെയ്താൽ) => Add to tracker (once recorded)
ട്രാക്കറിൽ: => In tracker:
ആ ദിവസം 4 എണ്ണം ആയി. വേറെ ദിവസം തിരഞ്ഞെടുക്കൂ => That day already has 4. Pick another day
ഇവിടെ എഴുതൂ => Write here
മറ്റുള്ളവ => Other
ചേർക്കുക => Add
ഒരു ദിവസം => a day
''')
add('''
👀 ചെക്ക് ചെയ്യാനുള്ള കാരൗസൽ => 👀 Carousels to check
കാരൗസൽ ചെക്ക് => Carousel check
ചെക്ക് ചെയ്യാൻ ഒന്നുമില്ല => Nothing to check
← ചാറ്റ് => ← Chats
സ്ലൈഡ് · => slides ·
ടിക്ക്</span> => ticked</span>
👀 തുറന്ന് ടിക്ക് ഇടുക => 👀 Open and tick
സ്ലൈഡ് ഇതുവരെ വന്നിട്ടില്ല => The slides have not arrived yet
ഈ കാരൗസൽ മുഴുവൻ ഒഴിവാക്കുക => Discard this whole carousel
✓ ടിക്ക് ഇട്ടു => ✓ Ticked
○ ഈ സ്ലൈഡിന് ടിക്ക് ഇടുക => ○ Tick this slide
⬆️ അപ്‌ലോഡർക്ക് അയക്കുക => ⬆️ Send to uploader
ടിക്ക് ഇട്ട ${keep.length} സ്ലൈഡ് അപ്‌ലോഡർക്ക് അയക്കട്ടെ? => Send the ${keep.length} ticked slide(s) to the uploader?
ബാക്കി ${left} ഒഴിവാക്കും. => The other ${left} will be left out.
✔ അപ്‌ലോഡർക്ക് അയച്ചു => ✔ Sent to the uploader
ഈ കാരൗസൽ മുഴുവൻ ഒഴിവാക്കണോ? => Discard this whole carousel?
✔ ഒഴിവാക്കി => ✔ Discarded
''')
keys=sorted(D,key=len,reverse=True)
for k in keys: s=s.replace(k,D[k])
open('index.html','w',encoding='utf8').write(s)
rest=re.findall(r'[\u0D00-\u0D7F][\u0D00-\u0D7F\u200c\u200d ,.!?:()&/–·\-+]*',s)
from collections import Counter
for k,v in Counter(rest).items(): print(v,k)
