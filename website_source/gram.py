# Writes the grammar practice sets. Format per question: question|right|wrong|wrong
from pathlib import Path
G = {}
def s(k, points, qs): G[k] = (points, [q for q in qs.strip().splitlines()])

s('3m','विरुद्ध अर्थाचे शब्द म्हणजे विरुद्धार्थी शब्द ~ एक म्हणजे एकवचन, अनेक म्हणजे अनेकवचन ~ वाक्याच्या शेवटी पूर्णविराम (.) देतात','''
‘दिवस’ चा विरुद्धार्थी शब्द कोणता?|रात्र|सकाळ|सूर्य
‘मोठा’ चा विरुद्धार्थी शब्द कोणता?|लहान|उंच|जाड
‘आंबा’ चे अनेकवचन कोणते?|आंबे|आंबा|आंब्या
‘फूल’ चे अनेकवचन कोणते?|फुले|फुला|फुलू
‘मुलगा’ चे स्त्रीलिंगी रूप कोणते?|मुलगी|मुलगे|मूल
प्रश्न विचारणाऱ्या वाक्याच्या शेवटी कोणते चिन्ह?|?|.|!
‘पाणी’ ला दुसरा शब्द कोणता?|जल|वारा|माती
गाईच्या पिलाला काय म्हणतात?|वासरू|करडू|शिंगरू
‘आनंद’ चा विरुद्धार्थी शब्द कोणता?|दुःख|हसू|खेळ
‘घोडा’ चे अनेकवचन कोणते?|घोडे|घोडी|घोड्या
''')
s('4m','व्यक्ती, वस्तू, ठिकाण यांच्या नावाला नाम म्हणतात ~ नामाऐवजी येणाऱ्या शब्दाला सर्वनाम म्हणतात ~ सारख्या अर्थाचे शब्द म्हणजे समानार्थी शब्द','''
यापैकी नाम कोणते?|पुस्तक|धावतो|सुंदर
यापैकी सर्वनाम कोणते?|तो|शाळा|वाचणे
‘सूर्य’ चा समानार्थी शब्द कोणता?|रवी|शशी|धरा
‘आई’ चा समानार्थी शब्द कोणता?|माता|भगिनी|कन्या
‘झाड’ चा समानार्थी शब्द कोणता?|वृक्ष|पर्ण|वन
‘राजा’ चे स्त्रीलिंगी रूप कोणते?|राणी|राजकन्या|राजपुत्र
‘स्वच्छ’ चा विरुद्धार्थी शब्द कोणता?|अस्वच्छ|निर्मळ|शुद्ध
‘नदी’ चे अनेकवचन कोणते?|नद्या|नदीस|नदे
‘रमा गाणे गाते.’ यातील विशेषनाम कोणते?|रमा|गाणे|गाते
‘मी’ हा शब्द कोणत्या जातीचा?|सर्वनाम|नाम|विशेषण
''')
s('5m','नामाबद्दल अधिक माहिती सांगणारा शब्द म्हणजे विशेषण ~ क्रिया दाखवून वाक्य पूर्ण करणारा शब्द म्हणजे क्रियापद ~ भूत, वर्तमान व भविष्य हे तीन काळ','''
‘लाल फूल’ यातील विशेषण कोणते?|लाल|फूल|दोन्ही नाही
‘मुलगा पळतो.’ यातील क्रियापद कोणते?|पळतो|मुलगा|यापैकी नाही
‘मी शाळेत गेलो.’ हा कोणता काळ?|भूतकाळ|वर्तमानकाळ|भविष्यकाळ
‘आई स्वयंपाक करते.’ हा कोणता काळ?|वर्तमानकाळ|भूतकाळ|भविष्यकाळ
‘आम्ही सहलीला जाऊ.’ हा कोणता काळ?|भविष्यकाळ|भूतकाळ|वर्तमानकाळ
‘पाच मुले’ यातील ‘पाच’ हे काय?|संख्याविशेषण|क्रियापद|सर्वनाम
‘उंच’ चा विरुद्धार्थी शब्द कोणता?|ठेंगणा|लांब|मोठा
‘पर्वत’ चा समानार्थी शब्द कोणता?|डोंगर|सागर|नभ
‘कवी’ चे स्त्रीलिंगी रूप कोणते?|कवयित्री|कविता|कवीण
‘गोड आंबा’ यातील नाम कोणते?|आंबा|गोड|दोन्ही नाही
''')
s('6m','नामाचे तीन मुख्य प्रकार: सामान्यनाम, विशेषनाम, भाववाचक नाम ~ वाक्प्रचार म्हणजे विशेष अर्थाने वापरलेला शब्दसमूह ~ विरामचिन्हांनी वाक्याचा अर्थ स्पष्ट होतो','''
यापैकी भाववाचक नाम कोणते?|गोडवा|गंगा|टेबल
यापैकी विशेषनाम कोणते?|गंगा|नदी|सौंदर्य
यापैकी सामान्यनाम कोणते?|शहर|पुणे|श्रीमंती
‘डोळ्यांत तेल घालून पाहणे’ म्हणजे?|अतिशय सावध राहणे|डोळे दुखणे|झोप काढणे
‘पोटात कावळे ओरडणे’ म्हणजे?|खूप भूक लागणे|पोट दुखणे|पक्षी पाळणे
‘आकाश’ चा समानार्थी शब्द कोणता?|गगन|धरणी|सलिल
उद्गार व्यक्त करण्यासाठी कोणते चिन्ह?|!|?|;
‘प्राचीन’ चा विरुद्धार्थी शब्द कोणता?|अर्वाचीन|पुरातन|जुना
‘बालपण’ हे कोणते नाम?|भाववाचक नाम|विशेषनाम|सामान्यनाम
‘विद्वान’ चे स्त्रीलिंगी रूप कोणते?|विदुषी|विद्वानी|विद्या
''')
s('7m','क्रियेबद्दल अधिक माहिती देणारा शब्द म्हणजे क्रियाविशेषण अव्यय ~ दोन शब्द किंवा वाक्ये जोडणारा शब्द म्हणजे उभयान्वयी अव्यय ~ म्हण म्हणजे अनुभवावर आधारित लोकप्रिय वाक्य','''
‘तो हळू चालतो.’ यातील क्रियाविशेषण कोणते?|हळू|तो|चालतो
‘राम आणि श्याम आले.’ यातील उभयान्वयी अव्यय कोणते?|आणि|आले|राम
‘टेबलाखाली मांजर आहे.’ यातील शब्दयोगी अव्यय कोणते?|खाली|मांजर|आहे
‘अबब! केवढा मोठा साप!’ यातील केवलप्रयोगी अव्यय कोणते?|अबब|साप|केवढा
‘अति तेथे ___’ म्हण पूर्ण करा.|माती|पाणी|शांती
‘थेंबे थेंबे तळे ___’ म्हण पूर्ण करा.|साचे|सुके|वाहे
‘रामाने आंबा खाल्ला.’ यातील ‘ने’ हा कोणत्या विभक्तीचा प्रत्यय?|तृतीया|षष्ठी|सप्तमी
‘रामाचा सदरा’ यातील ‘चा’ कोणत्या विभक्तीचा?|षष्ठी|प्रथमा|तृतीया
‘कृतज्ञ’ चा विरुद्धार्थी शब्द कोणता?|कृतघ्न|कृतार्थ|सुज्ञ
‘लवकर’ हे कोणत्या प्रकारचे क्रियाविशेषण?|कालवाचक|स्थलवाचक|प्रश्नार्थक
''')
s('8m','दोन वर्ण एकत्र येण्याच्या प्रक्रियेला संधी म्हणतात ~ दोन किंवा अधिक शब्द मिळून झालेला जोडशब्द म्हणजे समास ~ कर्ता, कर्म व क्रियापद यांच्या संबंधाला प्रयोग म्हणतात','''
‘विद्या + आलय’ यांचा संधी कोणता?|विद्यालय|विद्यलय|विद्याआलय
‘सूर्य + उदय’ यांचा संधी कोणता?|सूर्योदय|सूर्युदय|सूर्यादय
‘महा + ईश’ यांचा संधी कोणता?|महेश|महीश|महाइश
‘आईवडील’ हा कोणता समास?|द्वंद्व|बहुव्रीही|अव्ययीभाव
‘राजवाडा’ हा कोणता समास?|तत्पुरुष|द्वंद्व|अव्ययीभाव
‘प्रतिदिन’ हा कोणता समास?|अव्ययीभाव|द्वंद्व|बहुव्रीही
‘राम आंबा खातो.’ हा कोणता प्रयोग?|कर्तरी|कर्मणी|भावे
‘रामाने आंबा खाल्ला.’ हा कोणता प्रयोग?|कर्मणी|कर्तरी|भावे
‘तू अभ्यास कर.’ हे कोणत्या प्रकारचे वाक्य?|आज्ञार्थी|प्रश्नार्थी|उद्गारार्थी
‘देव + आलय’ यांचा संधी कोणता?|देवालय|देवलय|देवोलय
''')
s('9m','कर्तरी, कर्मणी व भावे हे प्रयोगाचे तीन प्रकार ~ उपमा, रूपक, अनुप्रास हे भाषेचे अलंकार ~ केवल, संयुक्त व मिश्र असे वाक्याचे प्रकार','''
‘आंब्यासारखे गोड फळ’ यात कोणता अलंकार?|उपमा|रूपक|अनुप्रास
‘विद्या हेच धन’ यात कोणता अलंकार?|रूपक|उपमा|यमक
एकाच अक्षराची पुनरावृत्ती होणारा अलंकार कोणता?|अनुप्रास|उपमा|रूपक
‘रामाने रावणास मारले.’ हा कोणता प्रयोग?|भावे|कर्तरी|कर्मणी
‘सीता गाणे गाते.’ हा कोणता प्रयोग?|कर्तरी|कर्मणी|भावे
‘पाऊस आला आणि शेतकरी आनंदले.’ हे कोणते वाक्य?|संयुक्त वाक्य|केवल वाक्य|मिश्र वाक्य
‘जो अभ्यास करतो, तो यशस्वी होतो.’ हे कोणते वाक्य?|मिश्र वाक्य|केवल वाक्य|संयुक्त वाक्य
‘नीळकंठ’ (शंकर) हा कोणता समास?|बहुव्रीही|द्वंद्व|अव्ययीभाव
‘सदाचार’ चा संधीविग्रह कोणता?|सत् + आचार|सद + चार|सदा + अचार
‘पंचवटी’ हा कोणता समास?|द्विगू|द्वंद्व|अव्ययीभाव
''')

s('3e','Use "a" before a consonant sound and "an" before a vowel sound ~ Add "s" to make many words plural ~ A sentence starts with a capital letter and ends with a full stop','''
Choose the right word: ___ apple|an|a|two
Choose the right word: ___ book|a|an|some of
What is the plural of "cat"?|cats|cates|cat
What is the opposite of "big"?|small|tall|long
What is the opposite of "hot"?|cold|warm|dry
Fill in: She ___ a girl.|is|are|am
Fill in: I ___ happy.|am|is|are
Which one is a naming word?|table|run|quickly
Fill in: They ___ my friends.|are|is|am
Which letter starts a sentence?|a capital letter|a small letter|a number
''')
s('4e','A noun names a person, place or thing ~ A verb tells what someone does ~ A pronoun is used in place of a noun','''
Which word is a noun?|school|jump|slowly
Which word is a verb?|write|chair|blue
Which word is a pronoun?|he|boy|sing
What is the plural of "box"?|boxes|boxs|boxies
What is the plural of "child"?|children|childs|childes
Fill in: The sun ___ in the east.|rises|rise|rising
Fill in: We ___ to school every day.|go|goes|going
What is the opposite of "early"?|late|soon|fast
Which word describes? "a red kite"|red|kite|a
Fill in: Ravi has a dog. ___ likes it.|He|She|They
''')
s('5e','An adjective describes a noun ~ Use past tense for actions that are over ~ Prepositions like in, on, under show place','''
What is the past tense of "go"?|went|goed|gone
What is the past tense of "eat"?|ate|eated|eaten
Which word is an adjective? "The tall tree fell."|tall|tree|fell
Fill in: The cat is ___ the table. (below it)|under|on|over
What is the plural of "leaf"?|leaves|leafs|leafes
Fill in: She ___ a letter yesterday.|wrote|writes|write
Which is a question word?|Where|Table|Happy
What is a word similar in meaning to "happy"?|glad|sad|angry
Fill in: This is ___ honest man.|an|a|many
Comparative of "big" is|bigger|more big|biggest
''')
s('6e','Simple present, past and future tell when an action happens ~ An adverb describes a verb ~ Conjunctions like and, but, because join ideas','''
Which word is an adverb? "He ran quickly."|quickly|ran|He
Fill in: I was tired ___ I went to bed.|so|but|or
Fill in: She is poor ___ honest.|but|so|because
Future tense: "I ___ visit Pune tomorrow."|will|was|did
Superlative of "good" is|best|goodest|better
What is the past tense of "bring"?|brought|bringed|brang
Fill in: He has been ill ___ Monday.|since|for|from
Fill in: We waited ___ two hours.|for|since|at
Opposite of "ancient" is|modern|old|historic
A group of bees is called a|swarm|herd|flock
''')
s('7e','Present continuous shows an action happening now ~ Present perfect uses has or have with the past participle ~ Articles a, an, the go before nouns','''
Fill in: Look! The baby ___.|is crying|cries|cried
Fill in: I ___ my homework already.|have finished|finishing|am finish
Past participle of "write" is|written|wrote|writed
Fill in: ___ Ganga is a holy river.|The|A|An
Choose the correct sentence.|He doesn't like tea.|He don't like tea.|He not likes tea.
Fill in: There isn't ___ milk left.|much|many|few
Fill in: She is good ___ drawing.|at|in|on
Which is an interjection?|Hurrah!|Quickly|Under
Meaning of the prefix in "unhappy" is|not|again|before
Fill in: If it rains, we ___ at home.|will stay|stayed|would have stayed
''')
s('8e','In the passive voice the receiver of the action comes first ~ Reported speech changes the tense after a past reporting verb ~ Modals like can, may, must show ability, permission or duty','''
Passive of "Ravi wrote a letter." is|A letter was written by Ravi.|A letter is written by Ravi.|Ravi was written by a letter.
Fill in: You ___ wear a helmet. (duty)|must|may|might
Reported: He said, "I am busy."|He said that he was busy.|He said that I am busy.|He says that he is busy.
Fill in: ___ I come in, sir?|May|Must|Will have
Choose the correct form: "Neither of the boys ___ present."|was|were|are
Fill in: By the time we arrived, the train ___.|had left|has left|leaves
"Break the ice" means|start a conversation|break a glass|feel cold
Fill in: She is the girl ___ won the prize.|who|which|whose
Synonym of "rapid" is|quick|slow|steady
Antonym of "generous" is|miserly|kind|liberal
''')
s('9e','Conditionals join a condition with its result ~ Gerunds are -ing forms used as nouns ~ Figures of speech such as simile and metaphor make language vivid','''
"As brave as a lion" is a|simile|metaphor|personification
"The wind whispered." is an example of|personification|simile|alliteration
"Time is money." is a|metaphor|simile|hyperbole
Fill in: If I had studied, I ___ passed.|would have|will have|would
In "Swimming is good exercise", "Swimming" is a|gerund|main verb|preposition
Passive of "They are building a house." is|A house is being built by them.|A house was built by them.|A house has built them.
Fill in: Hardly had he reached ___ it began to rain.|when|than|then
Fill in: He is too weak ___ walk.|to|for|that
Reported: She said to me, "Where do you live?"|She asked me where I lived.|She asked me where did I live.|She said me where I live.
One who writes poems is a|poet|novelist|editor
''')

s('5h','किसी व्यक्ति, वस्तु या स्थान के नाम को संज्ञा कहते हैं ~ संज्ञा की जगह आने वाले शब्द को सर्वनाम कहते हैं ~ उलटे अर्थ वाले शब्द विलोम कहलाते हैं','''
इनमें से संज्ञा कौन-सा शब्द है?|किताब|पढ़ना|सुंदर
इनमें से सर्वनाम कौन-सा है?|वह|घर|दौड़ना
‘दिन’ का विलोम क्या है?|रात|सुबह|शाम
‘लड़का’ का स्त्रीलिंग क्या है?|लड़की|लड़के|लड़कियाँ
‘पुस्तक’ का बहुवचन क्या है?|पुस्तकें|पुस्तका|पुस्तकी
‘पानी’ का पर्यायवाची क्या है?|जल|वायु|अग्नि
‘गरम’ का विलोम क्या है?|ठंडा|तेज़|नरम
‘बच्चा’ का बहुवचन क्या है?|बच्चे|बच्ची|बच्चो
‘मोर नाचता है।’ इसमें क्रिया कौन-सी है?|नाचता है|मोर|कोई नहीं
प्रश्नवाचक वाक्य के अंत में क्या लगाते हैं?|?|।|!
''')
s('7h','संज्ञा की विशेषता बताने वाला शब्द विशेषण है ~ काम का होना बताने वाला शब्द क्रिया है ~ भूत, वर्तमान और भविष्य तीन काल हैं','''
‘मीठा आम’ में विशेषण कौन-सा है?|मीठा|आम|कोई नहीं
‘मैं कल दिल्ली जाऊँगा।’ कौन-सा काल है?|भविष्य काल|भूत काल|वर्तमान काल
‘सीता ने गाना गाया।’ कौन-सा काल है?|भूत काल|भविष्य काल|वर्तमान काल
‘सूर्य’ का पर्यायवाची क्या है?|रवि|शशि|धरा
‘आँखों का तारा’ का अर्थ क्या है?|बहुत प्यारा|आँख की बीमारी|आकाश का तारा
‘विद्वान’ का स्त्रीलिंग क्या है?|विदुषी|विद्वानी|विद्या
‘लड़कपन’ कौन-सी संज्ञा है?|भाववाचक|व्यक्तिवाचक|जातिवाचक
‘और’ कैसा शब्द है?|समुच्चयबोधक|क्रिया|विशेषण
‘आदर’ का विलोम क्या है?|अनादर|सम्मान|सत्कार
‘राम ने रोटी खाई।’ में कर्ता कौन है?|राम|रोटी|खाई
''')
s('8h','दो वर्णों के मेल से होने वाला विकार संधि है ~ दो या अधिक शब्दों से बना नया संक्षिप्त शब्द समास है ~ विशेष अर्थ देने वाला वाक्यांश मुहावरा है','''
‘विद्या + आलय’ की संधि क्या है?|विद्यालय|विद्यलय|विद्याआलय
‘सूर्य + उदय’ की संधि क्या है?|सूर्योदय|सूर्युदय|सूर्यादय
‘माता-पिता’ में कौन-सा समास है?|द्वंद्व|बहुव्रीहि|अव्ययीभाव
‘राजपुत्र’ में कौन-सा समास है?|तत्पुरुष|द्वंद्व|अव्ययीभाव
‘नौ दो ग्यारह होना’ का अर्थ क्या है?|भाग जाना|गिनती करना|इकट्ठा होना
‘पेड़ से पत्ता गिरा।’ में कौन-सा कारक है?|अपादान|करण|संप्रदान
‘चाकू से फल काटा।’ में कौन-सा कारक है?|करण|अपादान|अधिकरण
‘धीरे-धीरे’ कौन-सा शब्द है?|क्रियाविशेषण|संज्ञा|सर्वनाम
‘उन्नति’ का विलोम क्या है?|अवनति|प्रगति|विकास
‘कमल’ का पर्यायवाची क्या है?|पंकज|नीरद|पवन
''')
s('9h','रचना के आधार पर वाक्य सरल, संयुक्त और मिश्र होते हैं ~ काव्य की शोभा बढ़ाने वाले तत्व अलंकार हैं ~ शब्द के आरंभ में उपसर्ग और अंत में प्रत्यय लगता है','''
‘चरण-कमल बंदौं’ में कौन-सा अलंकार है?|रूपक|उपमा|यमक
‘पीपर पात सरिस मन डोला’ में कौन-सा अलंकार है?|उपमा|रूपक|अनुप्रास
‘कनक कनक ते सौ गुनी’ में कौन-सा अलंकार है?|यमक|उपमा|रूपक
‘वह आया और चला गया।’ कौन-सा वाक्य है?|संयुक्त|सरल|मिश्र
‘जो मेहनत करता है, वह सफल होता है।’ कौन-सा वाक्य है?|मिश्र|सरल|संयुक्त
‘अपमान’ में उपसर्ग कौन-सा है?|अप|मान|अपमा
‘लड़कपन’ में प्रत्यय कौन-सा है?|पन|लड़क|कपन
‘दशानन’ (रावण) में कौन-सा समास है?|बहुव्रीहि|द्वंद्व|अव्ययीभाव
‘त्रिलोक’ में कौन-सा समास है?|द्विगु|द्वंद्व|तत्पुरुष
‘सज्जन’ का संधि-विच्छेद क्या है?|सत् + जन|सज + जन|सद + अजन
''')

for k,(p,qs) in G.items():
    Path(f'subjects/{k}.txt').write_text(f'@{k} 0|\nM {p}\n' + ''.join(f'Q {q}\n' for q in qs), encoding='utf-8')
print(len(G), sum(len(q) for _,q in G.values()))
