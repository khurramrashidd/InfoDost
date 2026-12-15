"""Interface text in English and Hindi. (Wikipedia content itself comes in all
13 languages; this is only the app's own buttons and labels.)"""

from __future__ import annotations

LANGUAGES = {"en": "English", "hi": "हिन्दी"}

S: dict[str, dict[str, str]] = {
    # ------------------------------------------------------------ shell
    "tagline": {"en": "Your friendly guide to Wikipedia in 13 languages",
                "hi": "13 भाषाओं में विकिपीडिया का आपका दोस्ताना साथी"},
    "by": {"en": "by Ibtidaa Tech", "hi": "Ibtidaa Tech की पेशकश"},
    "rights": {"en": "Ibtidaa Tech · From Beginning to Impact", "hi": "Ibtidaa Tech · शुरुआत से असर तक"},
    "nav_explore": {"en": "Explore", "hi": "खोजें"},
    "nav_agent": {"en": "Ask the agent", "hi": "एजेंट से पूछें"},
    "nav_learn": {"en": "Learn", "hi": "सीखें"},
    "nav_compare": {"en": "Compare", "hi": "तुलना"},
    "nav_discover": {"en": "Discover", "hi": "नया जानें"},
    "nav_list": {"en": "Reading list", "hi": "पढ़ने की सूची"},
    "nav_mcp": {"en": "MCP tools", "hi": "MCP टूल्स"},
    "nav_about": {"en": "About", "hi": "परिचय"},
    "ui_language": {"en": "App language", "hi": "ऐप की भाषा"},
    "wiki_language": {"en": "Wikipedia language", "hi": "विकिपीडिया की भाषा"},
    "wiki_language_help": {"en": "Articles are read from this language's Wikipedia.",
                           "hi": "लेख इसी भाषा के विकिपीडिया से पढ़े जाते हैं।"},
    "ai_services": {"en": "Free AI, tried in this order", "hi": "मुफ़्त AI, इसी क्रम में"},
    "ai_on": {"en": "on", "hi": "चालू"},
    "ai_no_key": {"en": "no key", "hi": "key नहीं"},
    "ai_rules": {"en": "Built-in rules (always on)", "hi": "बिल्ट-इन नियम (हमेशा चालू)"},
    "ai_left": {"en": "AI answers left this hour: {n}", "hi": "इस घंटे बचे AI जवाब: {n}"},
    "wiki_free": {"en": "Wikipedia tools need no key.", "hi": "विकिपीडिया टूल्स को किसी key की ज़रूरत नहीं।"},
    "limit_reached": {"en": "You have used this hour's {limit} {what}. Try again in about {minutes} min.",
                      "hi": "आपने इस घंटे के {limit} {what} इस्तेमाल कर लिए। लगभग {minutes} मिनट बाद फिर कोशिश करें।"},
    "what_ai": {"en": "AI answers", "hi": "AI जवाब"},
    "what_wiki": {"en": "Wikipedia lookups", "hi": "विकिपीडिया खोजें"},
    "wiki_error": {"en": "Could not get that from Wikipedia: {e}", "hi": "विकिपीडिया से यह नहीं मिल पाया: {e}"},
    "made_by": {"en": "Made by: {by}", "hi": "बनाया: {by}"},
    "rules_note": {"en": "The free AI services were busy, so InfoDost's built-in rules made this from the article text.",
                   "hi": "मुफ़्त AI सेवाएँ व्यस्त थीं, इसलिए InfoDost के बिल्ट-इन नियमों ने इसे लेख के पाठ से बनाया।"},
    "ai_details": {"en": "AI details", "hi": "AI विवरण"},
    "attribution": {"en": "Text from Wikipedia, CC BY-SA 4.0", "hi": "पाठ विकिपीडिया से, CC BY-SA 4.0"},
    "read_aloud": {"en": "Read aloud", "hi": "सुनें"},
    "stop": {"en": "Stop", "hi": "रोकें"},
    "no_voice": {"en": "No {lang} voice on this device", "hi": "इस डिवाइस पर {lang} आवाज़ नहीं है"},
    "tts_unsupported": {"en": "Read-aloud is not supported in this browser.",
                        "hi": "इस ब्राउज़र में सुनने की सुविधा नहीं है।"},
    "open_explore": {"en": "Open in Explore", "hi": "खोजें में खोलें"},
    "open_wiki": {"en": "Open on Wikipedia", "hi": "विकिपीडिया पर खोलें"},
    "add_list": {"en": "Add to reading list", "hi": "पढ़ने की सूची में जोड़ें"},
    "added": {"en": "Added to your reading list.", "hi": "आपकी पढ़ने की सूची में जुड़ गया।"},
    "already": {"en": "Already in your reading list.", "hi": "पहले से आपकी सूची में है।"},
    "list_full": {"en": "Your reading list is full ({n}). Remove some articles first.",
                  "hi": "आपकी सूची भर गई है ({n})। पहले कुछ लेख हटाएँ।"},
    "words": {"en": "words", "hi": "शब्द"},
    "min_read": {"en": "{n} min read", "hi": "{n} मिनट में पढ़ें"},
    # ---------------------------------------------------------- explore
    "explore_title": {"en": "Look up anything, in your language", "hi": "कुछ भी खोजें, अपनी भाषा में"},
    "explore_text": {
        "en": "Search Wikipedia in English, Hindi and 11 more languages. Read the summary, sections and map, "
              "hear it read aloud, see it in other languages, and save it to your reading list.",
        "hi": "अंग्रेज़ी, हिन्दी और 11 और भाषाओं में विकिपीडिया खोजें। सारांश, खंड और नक्शा पढ़ें, सुनें, "
              "दूसरी भाषाओं में देखें और अपनी पढ़ने की सूची में सहेजें।"},
    "search_label": {"en": "Search Wikipedia", "hi": "विकिपीडिया खोजें"},
    "search_ph": {"en": "e.g. Taj Mahal, Chandrayaan-3, photosynthesis",
                  "hi": "जैसे ताजमहल, चंद्रयान-3, प्रकाश संश्लेषण"},
    "search_btn": {"en": "Search", "hi": "खोजें"},
    "results_for": {"en": "{n} results for “{q}” on {lang} Wikipedia",
                    "hi": "{lang} विकिपीडिया पर “{q}” के {n} परिणाम"},
    "did_you_mean": {"en": "Did you mean: {s}", "hi": "क्या आपका मतलब था: {s}"},
    "no_results": {"en": "No articles found. Try other words or another language.",
                   "hi": "कोई लेख नहीं मिला। दूसरे शब्द या दूसरी भाषा आज़माएँ।"},
    "open": {"en": "Open", "hi": "खोलें"},
    "quick_picks": {"en": "Popular picks", "hi": "लोकप्रिय विषय"},
    "tab_summary": {"en": "Summary", "hi": "सारांश"},
    "tab_sections": {"en": "Sections", "hi": "खंड"},
    "tab_related": {"en": "Related", "hi": "संबंधित"},
    "tab_languages": {"en": "Languages", "hi": "भाषाएँ"},
    "tab_map": {"en": "Map", "hi": "नक्शा"},
    "tab_translate": {"en": "Translate", "hi": "अनुवाद"},
    "m_intro": {"en": "Intro", "hi": "परिचय"},
    "m_read": {"en": "Full read", "hi": "पूरा लेख"},
    "m_sections": {"en": "Sections", "hi": "खंड"},
    "m_languages": {"en": "Other languages", "hi": "दूसरी भाषाएँ"},
    "categories": {"en": "Categories", "hi": "श्रेणियाँ"},
    "disambig": {"en": "“{t}” can mean several things. Pick one:", "hi": "“{t}” के कई मतलब हो सकते हैं। एक चुनें:"},
    "download_md": {"en": "Download (.md)", "hi": "डाउनलोड (.md)"},
    "explain_this": {"en": "Explain or quiz this", "hi": "इसे समझाएँ या क्विज़ बनाएँ"},
    "sections_none": {"en": "This article has no sections.", "hi": "इस लेख में कोई खंड नहीं है।"},
    "related_title": {"en": "Similar articles", "hi": "मिलते-जुलते लेख"},
    "links_title": {"en": "Linked from this article", "hi": "इस लेख में दिए लिंक"},
    "languages_title": {"en": "This article exists in {n} other Wikipedia languages.",
                        "hi": "यह लेख {n} अन्य भाषाओं के विकिपीडिया में है।"},
    "in_app_langs": {"en": "In InfoDost's languages", "hi": "InfoDost की भाषाओं में"},
    "all_langs": {"en": "All languages", "hi": "सभी भाषाएँ"},
    "read_here": {"en": "Read here", "hi": "यहीं पढ़ें"},
    "map_none": {"en": "This article has no map location.", "hi": "इस लेख का नक्शे पर कोई स्थान नहीं है।"},
    "map_caption": {"en": "Location: {lat}, {lon}", "hi": "स्थान: {lat}, {lon}"},
    "translate_to": {"en": "Translate into", "hi": "किस भाषा में"},
    "translate_wiki": {"en": "From {lang} Wikipedia, written by its own editors",
                       "hi": "{lang} विकिपीडिया से, उसके अपने संपादकों द्वारा लिखा"},
    "translate_ai": {"en": "AI translation of this summary", "hi": "इस सारांश का AI अनुवाद"},
    "translate_btn": {"en": "Translate with free AI", "hi": "मुफ़्त AI से अनुवाद करें"},
    "no_wiki_version": {"en": "There is no {lang} Wikipedia article for this yet.",
                        "hi": "इसका {lang} विकिपीडिया लेख अभी नहीं है।"},
    "translate_failed": {"en": "The free AI services are busy right now. Try again in a minute.",
                         "hi": "मुफ़्त AI सेवाएँ अभी व्यस्त हैं। एक मिनट बाद फिर कोशिश करें।"},
    "same_lang": {"en": "Pick a language other than the article's own.", "hi": "लेख की अपनी भाषा से अलग भाषा चुनें।"},
    # ------------------------------------------------------------ agent
    "agent_title": {"en": "Ask the InfoDost agent", "hi": "InfoDost एजेंट से पूछें"},
    "agent_text": {
        "en": "Ask in English, Hindi, Hinglish or any of the 13 languages. The agent picks InfoDost's MCP tools, "
              "calls them through a real MCP session and answers only from Wikipedia. Open “How I answered” "
              "to see every tool call.",
        "hi": "अंग्रेज़ी, हिन्दी, हिंग्लिश या 13 में से किसी भी भाषा में पूछें। एजेंट InfoDost के MCP टूल चुनता है, "
              "उन्हें असली MCP सेशन से चलाता है और सिर्फ़ विकिपीडिया से जवाब देता है। हर टूल कॉल देखने के लिए "
              "“मैंने कैसे जवाब दिया” खोलें।"},
    "chat_ph": {"en": "Ask anything, e.g. Who built the Qutub Minar?",
                "hi": "कुछ भी पूछें, जैसे कुतुब मीनार किसने बनवाई?"},
    "answer_in": {"en": "Answer in", "hi": "जवाब की भाषा"},
    "try": {"en": "Try one:", "hi": "इनमें से आज़माएँ:"},
    "how_answered": {"en": "How I answered", "hi": "मैंने कैसे जवाब दिया"},
    "planned_by": {"en": "Tools chosen by: {by}", "hi": "टूल चुने: {by}"},
    "answered_by": {"en": "Answer written by: {by}", "hi": "जवाब लिखा: {by}"},
    "thinking": {"en": "Choosing tools and reading Wikipedia…", "hi": "टूल चुनकर विकिपीडिया पढ़ रहा हूँ…"},
    "clear_chat": {"en": "Clear chat", "hi": "चैट साफ़ करें"},
    "speak": {"en": "Or speak your question (Chrome / Edge):", "hi": "या अपना सवाल बोलें (Chrome / Edge):"},
    "speak_start": {"en": "Start speaking", "hi": "बोलना शुरू करें"},
    "listening": {"en": "Listening…", "hi": "सुन रहा हूँ…"},
    "speak_unsupported": {"en": "Voice input works in Chrome and Edge.", "hi": "आवाज़ से पूछना Chrome और Edge में चलता है।"},
    "speak_error": {"en": "Voice error:", "hi": "आवाज़ में दिक्कत:"},
    "too_long": {"en": "Please keep the question under {n} characters.", "hi": "कृपया सवाल {n} अक्षरों से छोटा रखें।"},
    "welcome": {"en": "Namaste! Ask me about any topic, a date in history, or say “surprise me”.",
                "hi": "नमस्ते! किसी भी विषय, इतिहास की किसी तारीख के बारे में पूछें, या कहें “कुछ भी”।"},
    # ------------------------------------------------------------ learn
    "learn_title": {"en": "Learn: explain simply, then quiz yourself", "hi": "सीखें: आसान भाषा में समझें, फिर क्विज़ दें"},
    "learn_text": {"en": "Choose an article, a level and a language. InfoDost explains it simply or makes a quiz from it.",
                   "hi": "लेख, स्तर और भाषा चुनें। InfoDost इसे आसान भाषा में समझाएगा या इससे क्विज़ बनाएगा।"},
    "topic": {"en": "Topic", "hi": "विषय"},
    "topic_ph": {"en": "e.g. Photosynthesis", "hi": "जैसे प्रकाश संश्लेषण"},
    "load": {"en": "Load article", "hi": "लेख लाएँ"},
    "level": {"en": "Level", "hi": "स्तर"},
    "lvl_kid": {"en": "Like I'm 10", "hi": "10 साल के बच्चे जैसा"},
    "lvl_student": {"en": "Student", "hi": "विद्यार्थी"},
    "lvl_expert": {"en": "Expert", "hi": "विशेषज्ञ"},
    "explain_in": {"en": "Language", "hi": "भाषा"},
    "explain_btn": {"en": "Explain simply", "hi": "आसान भाषा में समझाएँ"},
    "quiz_n": {"en": "Questions", "hi": "सवाल"},
    "quiz_btn": {"en": "Make a quiz", "hi": "क्विज़ बनाएँ"},
    "check": {"en": "Check my answers", "hi": "मेरे जवाब जाँचें"},
    "score": {"en": "You got {s} out of {n}.", "hi": "आपके {n} में से {s} सही हैं।"},
    "correct": {"en": "Correct.", "hi": "सही।"},
    "wrong": {"en": "Not quite. Answer: {a}", "hi": "सही नहीं। जवाब: {a}"},
    "download_quiz": {"en": "Download quiz (.md)", "hi": "क्विज़ डाउनलोड करें (.md)"},
    "tab_explain": {"en": "Explain simply", "hi": "आसान भाषा में"},
    "tab_quiz": {"en": "Quiz", "hi": "क्विज़"},
    "quiz_empty": {"en": "Could not make questions from this article. Try a longer article.",
                   "hi": "इस लेख से सवाल नहीं बन पाए। कोई लंबा लेख आज़माएँ।"},
    "working": {"en": "Working on it (the free AI can take up to a minute)…",
                "hi": "काम चल रहा है (मुफ़्त AI को एक मिनट तक लग सकता है)…"},
    # ---------------------------------------------------------- compare
    "compare_title": {"en": "Compare two topics", "hi": "दो विषयों की तुलना"},
    "compare_text": {"en": "Put two Wikipedia articles side by side and let free AI list what they share and how they differ.",
                     "hi": "दो विकिपीडिया लेख साथ रखें और मुफ़्त AI से जानें कि उनमें क्या समान है और क्या अलग।"},
    "first": {"en": "First topic", "hi": "पहला विषय"},
    "second": {"en": "Second topic", "hi": "दूसरा विषय"},
    "compare_btn": {"en": "Compare", "hi": "तुलना करें"},
    "overview": {"en": "Overview", "hi": "सार"},
    "aspect": {"en": "Aspect", "hi": "पहलू"},
    "similarities": {"en": "Similarities", "hi": "समानताएँ"},
    "differences": {"en": "Differences", "hi": "अंतर"},
    "need_two": {"en": "Type two topics.", "hi": "दो विषय लिखें।"},
    # --------------------------------------------------------- discover
    "discover_title": {"en": "Discover: on this day, and something random", "hi": "नया जानें: आज के दिन, और कुछ भी"},
    "discover_text": {"en": "See what happened on any date in history, or let InfoDost surprise you with a random article.",
                      "hi": "इतिहास में किसी भी तारीख को क्या हुआ देखें, या InfoDost से कोई भी लेख पाएँ।"},
    "otd": {"en": "On this day", "hi": "आज के दिन"},
    "date": {"en": "Date", "hi": "तारीख"},
    "kind": {"en": "Show", "hi": "दिखाएँ"},
    "k_selected": {"en": "Highlights", "hi": "मुख्य घटनाएँ"},
    "k_events": {"en": "Events", "hi": "घटनाएँ"},
    "k_births": {"en": "Births", "hi": "जन्म"},
    "k_deaths": {"en": "Deaths", "hi": "निधन"},
    "k_holidays": {"en": "Holidays", "hi": "त्योहार / दिवस"},
    "show": {"en": "Show", "hi": "दिखाएँ"},
    "random": {"en": "Random article", "hi": "कोई भी लेख"},
    "random_btn": {"en": "Surprise me", "hi": "चौंकाइए"},
    "nothing_day": {"en": "Nothing listed for this date.", "hi": "इस तारीख के लिए कुछ नहीं मिला।"},
    # ----------------------------------------------------- reading list
    "list_title": {"en": "Your reading list", "hi": "आपकी पढ़ने की सूची"},
    "list_text": {"en": "Articles you saved in this browser tab. Download them as PDF or Markdown before you close it; "
                          "nothing is stored on our server.",
                  "hi": "इस ब्राउज़र टैब में सहेजे गए लेख। टैब बंद करने से पहले PDF या Markdown में डाउनलोड करें; "
                        "हमारे सर्वर पर कुछ भी नहीं रखा जाता।"},
    "list_empty": {"en": "Your reading list is empty. Add articles from Explore, Discover or Compare.",
                   "hi": "आपकी सूची खाली है। खोजें, नया जानें या तुलना से लेख जोड़ें।"},
    "note": {"en": "My note", "hi": "मेरा नोट"},
    "remove": {"en": "Remove", "hi": "हटाएँ"},
    "clear_list": {"en": "Clear list", "hi": "सूची साफ़ करें"},
    "download_pdf": {"en": "Download PDF", "hi": "PDF डाउनलोड करें"},
    "download_list_md": {"en": "Download Markdown", "hi": "Markdown डाउनलोड करें"},
    "saved_n": {"en": "{n} saved", "hi": "{n} सहेजे गए"},
    # ------------------------------------------------------------- mcp
    "mcp_title": {"en": "Use InfoDost's tools in Claude, VS Code or any MCP app",
                  "hi": "InfoDost के टूल Claude, VS Code या किसी भी MCP ऐप में इस्तेमाल करें"},
    "mcp_text": {"en": "InfoDost is a real Model Context Protocol server, built with the official MCP Python SDK. "
                       "The same tools power this website's agent. Try one below, then connect it to your own AI app.",
                 "hi": "InfoDost एक असली Model Context Protocol सर्वर है, जो आधिकारिक MCP Python SDK से बना है। "
                       "इसी के टूल इस वेबसाइट के एजेंट को चलाते हैं। नीचे आज़माएँ, फिर अपने AI ऐप से जोड़ें।"},
    "tools": {"en": "Tools", "hi": "टूल्स"},
    "try_tool": {"en": "Try a tool", "hi": "टूल आज़माएँ"},
    "tool": {"en": "Tool", "hi": "टूल"},
    "run_tool": {"en": "Run tool", "hi": "टूल चलाएँ"},
    "connect": {"en": "Connect it to your AI app", "hi": "अपने AI ऐप से जोड़ें"},
    "resources_prompts": {"en": "Resource and prompts", "hi": "रिसोर्स और प्रॉम्प्ट"},
    # ------------------------------------------------------------ about
    "about_title": {"en": "About InfoDost", "hi": "InfoDost के बारे में"},
    "about_text": {
        "en": "InfoDost (“info friend”) makes Wikipedia easier to reach in Indian languages, and gives AI agents "
              "clean, cited facts through the Model Context Protocol. It is free, needs no sign-up, and works "
              "even when every AI service is busy.",
        "hi": "InfoDost (“जानकारी का दोस्त”) भारतीय भाषाओं में विकिपीडिया तक पहुँच आसान बनाता है, और Model Context "
              "Protocol से AI एजेंटों को साफ़, स्रोत-सहित तथ्य देता है। यह मुफ़्त है, साइन-अप नहीं चाहिए, और हर AI "
              "सेवा व्यस्त होने पर भी काम करता है।"},
    "sdg_title": {"en": "UN Sustainable Development Goals", "hi": "संयुक्त राष्ट्र सतत विकास लक्ष्य"},
    "sdg4": {"en": "Free explanations at three levels and instant quizzes in 13 languages help anyone learn, "
                   "in school or on their own.",
             "hi": "तीन स्तरों पर मुफ़्त व्याख्या और 13 भाषाओं में तुरंत क्विज़ हर किसी को सीखने में मदद करते हैं, "
                   "स्कूल में या अपने आप।"},
    "sdg16": {"en": "Target 16.10 is public access to information. InfoDost opens Wikipedia in 10 Indian languages, "
                    "with read-aloud and articles from each language's own editors.",
              "hi": "लक्ष्य 16.10 सूचना तक सार्वजनिक पहुँच है। InfoDost 10 भारतीय भाषाओं में विकिपीडिया खोलता है, "
                    "सुनने की सुविधा और हर भाषा के अपने संपादकों के लेखों के साथ।"},
    "sdg9": {"en": "An open-source MCP server and a no-key AI chain show how small teams can build reliable AI "
                   "tools on free infrastructure.",
             "hi": "ओपन-सोर्स MCP सर्वर और बिना key वाली AI श्रृंखला दिखाती है कि छोटी टीमें मुफ़्त ढाँचे पर भरोसेमंद "
                   "AI टूल कैसे बना सकती हैं।"},
    "company": {"en": "About Ibtidaa Tech", "hi": "Ibtidaa Tech के बारे में"},
    "company_text": {
        "en": "Ibtidaa Tech is an MSME (Udyam) registered startup by Khurram Rashid. It builds sustainable, "
              "AI-powered products as a service, turning meaningful ideas into real-world impact.",
        "hi": "Ibtidaa Tech, खुर्रम रशीद का MSME (उद्यम) पंजीकृत स्टार्टअप है। यह टिकाऊ, AI-आधारित उत्पाद सेवा के रूप में "
              "बनाता है और सार्थक विचारों को असली असर में बदलता है।"},
    "how_title": {"en": "How it works", "hi": "यह कैसे काम करता है"},
    "previous": {"en": "Earlier version", "hi": "पिछला संस्करण"},
    "previous_text": {"en": "InfoDost grew out of MCP Wikipedia Agent (Flask), which still runs on Render.",
                      "hi": "InfoDost, MCP Wikipedia Agent (Flask) से बना है, जो अब भी Render पर चलता है।"},
    "privacy": {"en": "Privacy", "hi": "निजता"},
    "privacy_text": {
        "en": "No sign-up and no database. Your chat, quiz and reading list live only in your browser tab. "
              "Questions go to Wikipedia and, for AI answers, to the free AI service that answers them.",
        "hi": "न साइन-अप, न डेटाबेस। आपकी चैट, क्विज़ और सूची सिर्फ़ आपके ब्राउज़र टैब में रहती है। सवाल विकिपीडिया को "
              "और AI जवाब के लिए उस मुफ़्त AI सेवा को जाते हैं जो जवाब देती है।"},
}


def translate(key: str, ui_lang: str = "en", /, **kwargs) -> str:
    entry = S.get(key)
    if not entry:
        return key
    text = entry.get(ui_lang) or entry["en"]
    return text.format(**kwargs) if kwargs else text
