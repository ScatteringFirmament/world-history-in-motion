// 选中某国以后，时间轴上只留相关条目。fam：国家组（组里任一国都算）；ev：每个条目关联的组或国名
window.REL={fam:Object.fromEntries(Object.entries({
GR:'Greek City-States|Peloponnesian League|Second Athenian League|Theban Hegemony|Boeotian League|Athenian Coalition|Aetolian League|Achaean League|Greek Colonies',
MK:'Macedonian Empire|Antigonid Dynasty|Antigonid Macedonia|Perdiccas|Polyperchon|Laomedon|Kingdom of Lysimachus|Seleucid Empire|Ptolemaic Kingdom',
RO:'Roman Republic|Roman Empire|Western Roman Empire',BY:'Byzantine Empire|Nicaean Empire|Empire of Trebizond|Despotate of Epirus|Empire of Thessalonica',
QI:'Qin|Qin Dynasty',WS:'Qin|Zhao|Wei|Han|Chu|Yan|Qi|Eastern Zhou|Zhongshan',HA:'Han Dynasty',SG:'Cao Wei|Shu Han|Eastern Wu|Han Dynasty',JN:'Western Jin|Cao Wei|Eastern Wu',NW:'Northern Wei',SO:'Northern Song',TA:'Tang Dynasty',YU:'Yuan Dynasty',MI:'Ming Dynasty|Southern Ming',QN:'Qing Dynasty|Later Jin Dynasty',RC:'Republic of China',PC:"People's Republic of China|Communist Party of China|Chinese Communists",
JP:'Asuka Japan|Nara Japan|Heian Japan|Kamakura Shogunate|Kenmu Restoration|Ashikaga Shogunate|Warring States Japan|Tokugawa Shogunate|Empire of Japan|Japan|Northern Fujiwara',
KO:"Goguryeo|Baekje|Unified Silla|Goryeo|Joseon|Korean Empire|Republic of Korea|Democratic People's Republic of Korea",MO:'Mongol Empire|Yuan Dynasty|Golden Horde|Ilkhanate|Chagatai Khanate',TI:'Timurid Empire',VN:'Đại Việt|Nguyễn Dynasty|French Indochina|Republic of Vietnam|Democratic Republic of Vietnam',
IN:'British Raj|Republic of India|Islamic Republic of Pakistan',MU:'Mughal Empire|Maratha Empire|British East India Company',
FR:'Kingdom of France|French First Republic|First French Empire|French Second Republic|Second French Empire|French Third Republic|Vichy France|Free French|French Fourth Republic|French Fifth Republic|New France|French Africa',
FK:'Kingdom of the Franks|Salian Franks|Ripuarian Franks|West Franks|East Franks|Lotharingia|Merovingian Empire|Carolingian Empire|Kingdom of Neustria',WG:'Visigothic Kingdom|Visigoths',
EN:'Kingdom of England|Commonwealth of England|Kingdom of Great Britain|United Kingdom|British Colonial Empire|English Colonial Empire|Angevin Empire',AS:'Kingdom of Wessex|Kingdom of Mercia|Kingdom of Northumbria|Kingdom of East Anglia|Anglo-Saxon England',SC:'Kingdom of Scotland|Kingdom of Great Britain',CW:'Commonwealth of Australia|Canada|New Zealand|British Raj|South Africa',
VK:'Scandinavian minor kingdoms|Viking settlements|Danelaw|Kingdom of Denmark|Old Kingdom of Norway|Norse',SE:'Kingdom of Sweden|United Kingdoms of Sweden and Norway',DK:'Kingdom of Denmark|Denmark-Norway|Denmark',NO:'Kingdom of Norway|Old Kingdom of Norway',
HR:'Holy Roman Empire|Holy Roman Empire Minor States|Kingdom of Germany',AT:'House of Habsburg|Habsburg Monarchy|Austrian Empire|Austria-Hungary|Republic of Austria|Second Republic of Austria',PR:'Brandenburg-Prussia|Kingdom of Prussia|North German Confederation|Electorate of Brandenburg|Duchy of Prussia',DE:'North German Confederation|German Empire|Weimar Republic|Nazi Germany|Federal Republic of Germany|German Democratic Republic',SX:'Electorate of Saxony|Kingdom of Saxony',
RU:"Grand Principality of Moscow|Tsardom of Russia|Russian Empire|Russian Republic|Russian State|Republics of the Soviet Union|Union of Soviet Socialist Republics",KR:"Kievan Rus'|Principality of Kiev",
SP:'Spanish Empire|Kingdom of Spain|Iberian Union|First Spanish Republic|Second Spanish Republic|Francoist Spain|Spanish Nationalists',CS:'Crown of Castile|Kingdom of Castile|Kingdom of León',AR:'Crown of Aragon|Kingdom of Aragon',PT:'Kingdom of Portugal|Portuguese Empire|Portuguese Republic|Portuguese Colonies|Portuguese Africa|Iberian Union',NL:'Dutch Republic|Netherlands|Union of Utrecht|Dutch East India Company|Dutch East Indies|Batavian Republic',BE:'Kingdom of Belgium|Belgian Congo',LX:'Luxembourg',
PL:'Kingdom of Poland|House of Jagiellon|Polish-Lithuanian Commonwealth|Second Polish Republic|Republic of Poland|Poles',LT:'Grand Duchy of Lithuania|House of Jagiellon|Polish-Lithuanian Commonwealth',HU:"Kingdom of Hungary|Hungary|Hungarian People's Republic",BO:'Kingdom of Bohemia',CZ:'Czechoslovakia',SR:'Kingdom of Serbia|Serbian Empire|Moravian Serbia|Serbian Despots|Principality of Serbia|Kingdom of Yugoslavia|Socialist Federal Republic of Yugoslavia',BG:'First Bulgarian Empire|Second Bulgarian Empire|Kingdom of Bulgaria|Principality of Bulgaria',GK:'Kingdom of Greece|First Hellenic Republic|Second Hellenic Republic',
OT:'Ottoman Empire|Republic of Turkey',CR:'Kingdom of Jerusalem|County of Tripoli|Principality of Antioch|County of Edessa',AY:'Ayyubid Sultanate',MM:'Mamluk Sultanate',FA:'Fatimid Caliphate',SJ:'Great Seljuk Empire|Sultanate of Rum',AB:'Abbasid Caliphate',UM:'Umayyad Caliphate',RA:'Rashidun Caliphate',PA:'Parthian Empire',SS:'Sasanian Empire',IR:'Safavid Dynasty|Qajar Dynasty|Pahlavi Dynasty',PE:'Achaemenid Empire',CA:'Carthage',
PO:'Papal States',VE:'Republic of Venice',GE:'Republic of Genoa',FL:'Republic of Florence|Grand Duchy of Tuscany',IT:'Kingdom of Sardinia|House of Savoy|Kingdom of Italy|Republic of Italy',OS:'Ostrogothic Kingdom|Ostrogoths',SI:'Kingdom of Sicily|House of Anjou-Sicily|Kingdom of Naples|Kingdom of the Two Sicilies',GN:'Emirate of Granada',
US:'United States of America',CO:'Confederate States of America|United States of America',MX:'Mexico|Mexicans|First Mexican Empire|Second Mexican Empire',AZ:'Aztec Triple Alliance',CU:'Republic of Cuba|Communist Cuba',IS:'State of Israel',EG:'Kingdom of Egypt|Republic of Egypt|United Arab Republic|Khedivate of Egypt|Muhammad Ali Dynasty',ID:'Republic of Indonesia|Dutch East Indies',GH:'Ghana|British Gold Coast',FI:'Republic of Finland',MY:'Federation of Malaya|British Colonial Empire|Sultanate of Johor',TH:'Kingdom of Thailand'
}).map(([k,v])=>[k,v.split('|')])),
ev:Object.fromEntries(`marathon GR PE;thermopylae GR PE;socrates GR;gaugamela MK PE;changping QI,Zhao;cannae RO CA;caesar RO;teutoburg RO;chibi SG;romulus RO,Ostrogoths;tours FK UM,Aquitaine;lindisfarne AS VK;charlemagne FK PO BY;otto HR PO,Kingdom of Germany;hastings EN,Duchy of Normandy;jerusalem CR FA;hattin CR AY;magnacarta EN PO;baghdad MO AB;messina SI,House of Anjou-Sicily GE;agincourt EN FR;orleans EN FR;constantinople BY OT GE VE;bosworth EN;granada CS AR GN;columbus CS AR SP;david FL;theses HR SX PO;mohacs HU OT;armada EN SP NL;prague HR BO AT;vienna AT OT PL HR;torbay EN NL;union EN SC;declaration US EN;yorktown US EN FR;bastille FR;borodino FR RU;waterloo FR EN PR NL;chapultepec US MX;gettysburg CO;sedan FR DE PR;commune FR;winterpalace RU;yellow DE FR EN NL BE LX;singapore JP EN CW MY TH;midway US JP;kursk DE RU;normandy US EN CW DE FR;surrender JP US EN RU RC CW FR NL;airlift DE US EN FR RU;prc PC RC;inchon KO US PC;everest EN CW,Kingdom of Nepal;dienbienphu FR VN;sputnik RU US`.split(';').map(s=>{const i=s.indexOf(' ');return [s.slice(0,i),s.slice(i+1).split(',').flatMap((t,j)=>{if(!j)return t.trim().split(' ');const m=t.match(/^(.*?)((?: [A-Z]{2})*)$/);return [m[1].trim(),...m[2].trim().split(' ').filter(Boolean)]})]}))};
// 可以衔接的前后政权：同一个国家换了名号、合并或复国。被外人灭掉的不算（东罗马→奥斯曼、西哥特→倭马亚）。@ 后面是同一个名字第二次出现时的起始年
REL.chain=`Roman Republic>Roman Empire>Byzantine Empire>Nicaean Empire>Byzantine Empire@1262
Roman Empire>Western Roman Empire
Visigoths>Visigothic Kingdom
Ostrogoths>Ostrogothic Kingdom
Salian Franks>Kingdom of the Franks>West Franks>Kingdom of France>French First Republic>First French Empire>Kingdom of France@1816>French Second Republic>Second French Empire>French Third Republic>Vichy France>French Fourth Republic>French Fifth Republic
Kingdom of the Franks>Merovingian Empire>Carolingian Empire>Kingdom of Neustria>Kingdom of the Franks@732
Free French>French Fourth Republic
Kingdom of the Franks>East Franks>Kingdom of Germany>Holy Roman Empire
Kingdom of Wessex>Kingdom of England>Commonwealth of England>Kingdom of England@1662>Kingdom of Great Britain>United Kingdom
Kingdom of Scotland>Kingdom of Great Britain
House of Habsburg>Habsburg Monarchy>Austrian Empire>Austria-Hungary>Republic of Austria>Second Republic of Austria
Margraviate of Brandenburg>Electorate of Brandenburg>Brandenburg-Prussia>Kingdom of Prussia>North German Confederation>German Empire>Weimar Republic>Nazi Germany>Federal Republic of Germany
Teutonic Order>Duchy of Prussia>Brandenburg-Prussia
Kingdom of León>Crown of Castile
Kingdom of Castile>Crown of Castile>Spanish Empire
Kingdom of Aragon>Crown of Aragon>Spanish Empire
Crown of Castile>Kingdom of Spain>Second Spanish Republic>Francoist Spain
Spanish Empire>Kingdom of Spain@1880
Spanish Nationalists>Francoist Spain
Kingdom of Portugal>Portuguese Republic
Union of Utrecht>Dutch Republic>Batavian Republic>Netherlands
Old Kingdom of Norway>Kalmar Union>Denmark-Norway>United Kingdoms of Sweden and Norway>Kingdom of Norway@1905
Kingdom of Denmark>Kalmar Union
Denmark-Norway>Denmark
Kingdom of Poland>House of Jagiellon>Polish-Lithuanian Commonwealth>Duchy of Warsaw>Second Polish Republic>Republic of Poland
Grand Duchy of Lithuania>House of Jagiellon
Ottoman Empire>Republic of Turkey
Grand Principality of Moscow>Tsardom of Russia>Russian Empire>Russian Republic>Republics of the Soviet Union>Union of Soviet Socialist Republics
Macedonian Empire>Antigonid Dynasty>Antigonid Macedonia
First Hellenic Republic>Kingdom of Greece
County of Savoy>Duchy of Savoy>House of Savoy>Kingdom of Sardinia>Kingdom of Italy>Republic of Italy
Republic of Florence>Grand Duchy of Tuscany
Norman Italy>Kingdom of Sicily
Kingdom of Naples>Kingdom of the Two Sicilies
Kingdom of Serbia>Kingdom of Yugoslavia>Socialist Federal Republic of Yugoslavia
First Bulgarian Empire>Second Bulgarian Empire
Principality of Bulgaria>Kingdom of Bulgaria>People's Republic of Bulgaria
Kingdom of Hungary>Hungary>Hungarian People's Republic
United Principalities of Moldavia and Wallachia>Kingdom of Romania>Socialist Republic of Romania
First Mexican Empire>Mexico
Electorate of Saxony>Kingdom of Saxony
Duchy of Bavaria>Kingdom of Bavaria
Irish Free State>Éire
Kingdom of Iceland>Republic of Iceland
Republic of Cuba>Communist Cuba
Qin>Qin Dynasty>Han Dynasty>Cao Wei>Western Jin
Later Jin Dynasty>Qing Dynasty
Mongol Empire>Yuan Dynasty>Ming Dynasty>Qing Dynasty>Republic of China
Northern Zhou>Sui Dynasty>Tang Dynasty
Yuan Dynasty>Northern Yuan
Asuka Japan>Nara Japan>Heian Japan>Kamakura Shogunate>Kenmu Restoration>Ashikaga Shogunate>Warring States Japan>Tokugawa Shogunate>Empire of Japan>Japan
Unified Silla>Goryeo>Joseon>Korean Empire
Đại Việt>Nguyễn Dynasty
Rashidun Caliphate>Umayyad Caliphate>Abbasid Caliphate
Emirate of Córdoba>Caliphate of Córdoba
Ayyubid Sultanate>Mamluk Sultanate
Safavid Dynasty>Afsharid Iran>Qajar Dynasty>Pahlavi Dynasty
British East India Company>British Raj>Republic of India
Muhammad Ali Dynasty>Khedivate of Egypt
Kingdom of Egypt>Republic of Egypt>United Arab Republic
Ayutthaya Kingdom>Thonburi Kingdom>Rattanakosin Kingdom>Kingdom of Thailand
Emirate of Nejd>Third Saudi State>Kingdom of Hejaz and Nejd>Kingdom of Saudi Arabia`.split('\n').map(l=>l.split('>').map(x=>{const [n,y]=x.split('@');return [n,y?+y:null]}));
// 时间轴上位置不够时先写名字的条目
REL.top=new Set('declaration philadelphia1787 sumter1861 pearl punic1 cannae caesar actium31 rome410 constantinople330 constantinople vienna1529 gallipoli1915 turkey1923 orleans castillon1453 bastille coronation1804 waterloo verdun normandy hastings magnacarta armada trafalgar britain40 otto theses westphalia grunwald lublin1569 partition poland39 warsaw1944 granada columbus voc1602 mariatheresa1741 congress1815 sarajevo frederick jena1806 empire1871 marathon salamis480 chaeronea338 alexander perry meiji hiroshima1945 opium1841 poltava winterpalace stalingrad eidsvoll1814 charlemagne clovis tours leiden1574 nika fourth manzikert vienna'.split(' '));
