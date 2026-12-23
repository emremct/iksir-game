"""Everything that is said in the game: (id, who, text on the screen, text for the voice when it differs)."""
AND=['Türküm, doğruyum, çalışkanım.','İlkem; küçüklerimi korumak, büyüklerimi saymak, yurdumu, milletimi özümden çok sevmektir.','Ülküm; yükselmek, ileri gitmektir.','Ey büyük Atatürk! Açtığın yolda, gösterdiğin hedefe durmadan yürüyeceğime ant içerim.','Varlığım Türk varlığına armağan olsun.','Ne mutlu Türküm diyene!']
RAW='''
y1|n|2006. Lise son. Üçü de on sekizini doldurmuş.|İki bin altı. Lise son. Üçü de on sekizini doldurmuş.
y2|emre|Lan koşun, Cafer çıkmış kürsüye!
y3|onur|Oğlum daha gözüm açılmadı ya.
y4|omer|Arkadan gireriz, bir şey olmaz.
cafer1|cafer|Günaydın arkadaşlar!
crowd1|crowd|Sağ ol!
cafer2|cafer|Rahat! Hazır ol! Evet kızım, başla.
cafer3|cafer|Sessiz olun biraz! Hadi, sırayla sınıflara.
cafer4|cafer|Onur! Oğlum sen bir gel hele.
kose1|emre|Minderler duruyor mu? Oh, duruyor.
kose2|omer|Güzin Hoca geç gelecekmiş. Yayılın.
kose3|onur|Oh be! İlk ders boş, mis gibi.
dergi1|omer|Bu haftaki çıktı. Şu balon boş, bir şey yazsana.
dergi2|omer|Salak ya! Çok iyi lan bu.
dergi3|emre|Eh işte. Olmuş gibi.
dergi4|omer|Oğlum bu ne ya? Hiç gülmedim.
resim1|omer|Cafer'i çizsene lan.
resim2|emre|Aynı adam bu! Gözlüğe bak ya.
resim3|omer|Ver ver, asıyorum bunu.
muzik1|emre|Yavaş çevir, kaçırıyorsun. Cızırtı bitince bırak.
muzik2|onur|Kutup Işığı bu! Dokunma, kalsın!
muzik3|omer|Uykusuz Şehir... Bu şarkıya ölürüm ya.
muzik4|emre|Paslı Makas lan! Aç aç, sonuna kadar aç!
dans1|emre|Dün gece indirdim bunu. Dört saat sürdü lan.
dans2|onur|Sıraları çekin, sıraları! Hadi!
dans3|onur|Tam güzel yerindeydi ya.
dans4|guzin|Herkes yerine! Sıralar da düzelecek.
para1|onur|Acayip acıktım ya. Şöyle bol mayonezli bir sosisli olsa...
para2|omer|Bir buçuk lira. Sende var mı?
para3|onur|Yok, kontöre gitti hepsi. Milletten yirmi beşer kuruş toplarım ben.
iste1|onur|Yirmi beş kuruşun var mı ya? Vallahi veririm.
iste2|onur|Ya yirmi beş kuruş çıkar mı senden?
iste3|onur|Bir yirmi beş kuruş versene. Açım, vallahi açım.
iste4|onur|Hocam... şey, yirmi beş kuruşunuz var mıydı?
burak1|burak|Bir şey soracağım, bilirsen veririm. Yedi kere sekiz?
burak2|burak|Oha, bildi! Al, helal olsun.
burak3|burak|Elli altı lan, elli altı! Neyse, al hadi.
recep1|recep|Al. Ama bir ısırık alırım, baştan söyleyeyim.
hazal1|hazal|Sınıfta dans etmişsiniz diyorlar. Bana da göster, vereyim.
hazal2|hazal|Ay çok kötüydü! Tamam, al, hak ettin.
sedat1|sedat|Yüz yirmi beşin yüzde yirmisi? Kafadan.
sedat2|sedat|Hah! Demek ki isteyince oluyormuş. Al.
sedat3|sedat|Yirmi beş oğlum, yirmi beş! Al, al, git.
guzin1|guzin|Dur, önce bir şey soracağım. Herkes mi, herkez mi?
guzin2|guzin|Aferin. Al, ama abur cubura verme.
guzin3|guzin|Of, Onur... Herkes! S ile! Al, git.|Of, Onur... Herkes! Se ile! Al, git.
para4|onur|Aa, yirmi beş kuruş! Kimse görmedi, değil mi?
para5|onur|Oldu lan, bir buçuk lira! Koş kantine!
sos1|onur|Abi bir sosisli! Mayonezi bol olsun.
sos2|kantinci|Ne bu, kumbarayı mı kırdın?
sos3|kantinci|Al, mayonez orada. Kendin sık.
sos4|kantinci|Oğlum şişeyi boşalttın ya!
sos5|kantinci|Tamam, güzel oldu. Afiyet olsun.
sos6|kantinci|Bu kadar mı? Hani bol diyordun?
sos7|onur|Ya sosislim... Isırmadım bile!
sos8|kantinci|Git sen, git. Ben kenara koyarım.
tahta1|sedat|Ne bu böyle?
tahta2|emre|Sedat geliyor, Sedat!
geri1|omer|Lan! Onur! Geldin!
geri2|onur|Ya tam alışmıştım.
geri3|emre|Bir ders sürüyormuş demek ki.
geri4|omer|Çıkışta Karaköy'e inelim mi? Oradan Taksim'e yürürüz.
yol1|n|O akşam, Karaköy.
yol2|omer|Sigara kaldı mı?
yol3|emre|Bir tane.
yol4|onur|Olsun, döneriz.
yol5|emre|Ne gündü ama.
yol6|omer|Adam yok oldu lan. Gözümün önünde.
yol7|onur|Ayakkabılar niye kaldı, ben onu anlamadım.
yol8|emre|Sosisli havada gidiyordu oğlum. Rüyama girecek.
yol9|omer|Seneye ne olacak ya? Kim nereye gider?
yol10|onur|Grup kurarız. Adı da İksir olur.
yol11|emre|Davul benim.
yol12|omer|Sen davul çalmıyorsun ki.
yol13|emre|Öğrenirim. Daha çok vakit var.
yol14|onur|Bu son ha. Bırakıyorum.
yol15|omer|Dün de sondu.
yol16|kantinci|Simit! Taze simit!
yol17|emre|Geldik be!
yol18|onur|Yarın yine gelir miyiz?
yol19|omer|Geliriz tabii.
yol20|n|Sonra herkes bir yere gitti. Ama o yokuş hâlâ orada.
yol21|onur|Bu yokuş niye bitmiyor ya?
yol22|emre|Az kaldı işte, kule göründü.
yol23|omer|Dur, bir soluklanalım. Bacağım koptu.
puan1|omer|Gel gel, şuraya oturalım. Öldüm.
puan2|emre|Geçenlere puan verelim mi? On üzerinden.
puan3|onur|Olur. Ama torpil yok.
puan4|emre|Oha. Çok güzeldi lan.
puan5|omer|Gülüşünü gördünüz mü ya?
puan6|onur|Bu başka bir şeydi.
puan7|emre|Bitti. Ben âşık oldum.
puan8|omer|Televizyonda mı oynuyor bu?
puan9|w6|Pardon, siz ne yapıyorsunuz orada?
puan10|onur|Şey... biz... puan veriyorduk da.
puan11|w6|Hadi ya? Dur, ben de size vereyim o zaman.
puan12|w6|Üçünüze toplam... üç.
puan13|emre|Kişi başı bir düşüyor.
puan14|omer|Kalkın, kalkın. Rezil olduk.
n1|n|Bir gün...
n2|n|...üç arkadaş düşünürler.
n3|n|Ve akıllarına bir fikir gelir.
n4|n|Görünmezlik iksiri yapmaya karar verirler.
n5|n|Çalışırlar...
n6|n|Çalışırlar...
n7|n|Çalışırlar...
n8|n|Veee bulurlar!
n9|n|Denemek için aralarında kura çekerler.
n10|n|Uzun kalemi Onur çeker.
n11|n|Ve iksiri içer.
n12|n|Birkaç dakika sonra...
n13|n|Onur yok olur!!!
n14|n|Emre ve Ömer şaşırırlar.
n15|n|Onur'u geri getirmek için bir iksir daha yapmalılar.
n16|n|Ama boş verirler...
e1|n|Ama Onur görünmezliğin tadını çıkarır.
emre1|emre|Of, çok sıkıldım ya. Bu teneffüs de bitmiyor.
onur1|onur|Bir şey yapalım ya. Ne bileyim, acayip bir şey.
omer1|omer|Hmm... Dur, dur. Aklıma bir şey geliyor.
omer2|omer|Buldum! Görünmezlik iksiri yapalım!
emre2|emre|Ne iksiri? Oğlum sen iyi misin?
omer3|omer|Oğlum düşünsene, kimse görmüyor seni. Girersin öğretmenler odasına, bakarsın sorulara.
onur2|onur|Kantinden de sosisli alırız o zaman. Bol mayonezli! Varım ben.
emre3|emre|İyi, yapalım. Matematikten kalıyorum zaten.
omer4|omer|İki kola... azıcık tebeşir tozu... biraz da silgi.
emre4|emre|Küpün hacmi, artı x kare bölü dört... eşittir görünmezlik!
onur3|onur|Karıştırıyorum da... Abi bu leş gibi kokuyor.
omer5|omer|Oldu lan! Vallahi oldu!
emre5|emre|Oğlum biz var ya... dâhiyiz biz!
onur4|onur|İyi de, bunu kim içecek?
emre6|emre|Bana bakmayın, midem bozuk benim.
omer6|omer|Ben de içemem. Ben... gözlüklüyüm.
omer7|omer|Kura çekelim. Üç kalem var, uzunu çeken içer.
emre7|emre|Kısa! Oh be!
omer8|omer|Benimki de kısa. Çok şükür.
onur5|onur|...Uzun.
onur6|onur|Yine mi ben ya? Tahtaya da hep ben kalkıyorum!
emre8|emre|Hadi Onur, hadi. Bir dikişte.
omer9|omer|Bir şey olursa eczane karşıda.
onur7|onur|Annem öldürür beni... Neyse. Hadi bismillah.
onur8|onur|Tebeşirli kola işte... Bir şey olduğu yok.
onur9|onur|Bakın, duruyorum hâlâ. Dedim size, bu iş olma—
emre9|emre|Onur?.. Onur!
omer10|omer|Ayakkabıları kalmış lan.
emre10|emre|Oğlum çalıştı... Lan çalıştı!
ghost1|ghost|Ne oldu? Ne bakıyorsunuz lan öyle?
omer11|omer|Onur, sesin geliyor da... sen yoksun.
ghost2|ghost|Nasıl yokum? Buradayım işte!
emre11|emre|Yine mi yapacağız? Küptü, x kareydi, tebeşirdi...
omer13|omer|Zil çaldı.
emre12|emre|Kantinde sosisli bitmeden gidelim mi?
omer14|omer|Gidelim.
ghost3|ghost|Nereye? Lan! Nereye?
ghost4|ghost|İyi ya... Sözlüye de kalkmam artık.
m1|omer|Tamam, ne lazım? İki kola, tebeşir, silgi... Bir de bardak.
m2|emre|Ben tahtada hesabını yapayım, sen topla gel.
m3|onur|Kolanın biri bahçede. Dün bankta unuttum.
m4|omer|Tebeşir tamam.
m5|omer|Kim silmiş bu kadar ya?
m6|kantinci|Bardak mı? Al koçum.
m7|kantinci|Kola bir lira. Veresiye de yok.
m8|omer|Abi yarın getirsem?
m9|kantinci|Of... Al hadi, al. Deftere yazıyorum.
m10|omer|Isınmış ama idare eder.
m11|hazal|Ne yapıyorsunuz siz yine ya?
m12|recep|Sosisli bitiyor lan, koşun!
m13|cafer|Koşma! Koridorda koşma oğlum!
m14|omer|Hepsi tamam. Sınıfa dönüyorum.
f1|emre|Ver şu tebeşiri, ben yazarım.
f2|emre|Yok ya, saçma oldu. Sil, sil.
f3|emre|Oldu! Matematikten de geçerim ben artık.
x1|onur|Oldu mu bu? Fokurduyor lan!
g1|ghost|Dur bir dakika... Kimse görmüyor beni!
g2|ghost|Önce sorular. Öğretmenler odası koridorun sonunda.
g3|ghost|Biri bakarsa dururum. Yerde bir çift ayakkabı, ne var yani?
g4|ghost|Sorular bunlar! İyi de... hiçbirini bilmiyorum ki.
g5|ghost|Şimdi sıra sosislimde. Parasını verdim ben onun.
g6|ghost|Oh, hâlâ sıcak. Mayonezi de duruyor.
h1|cafer|Kimin bu ayakkabılar?
h2|cafer|Allah Allah... Yürüyor bu ayakkabı!
h3|cafer|Burada biri mi var?
k1|kantinci|Sosisli nerede ya? Şimdi buradaydı!
e2|emre|Ömer... Sosisli uçuyor.
e3|omer|Boş ver oğlum, ye sen.
'''
# arguments: teacher, then rounds of (question, three answers of Onur, what the teacher says to each); id = set + round + 0..6
ARG=dict(
ay=('cafer',[('Onur, oğlum, ne bu ayağındaki?',['Ayakkabı hocam.','Siyahlar ıslaktı hocam, vallahi.','Ya hocam, bir tek beni mi görüyorsunuz?'],['Dalga geçme benimle!','Eylülden beri mi kurumadı?','Bir tek seninki kırmızı da ondan!']),
 ('Yarın siyah giyeceksin, o kadar.',['Yarın cumartesi hocam.','Tamam ya, tamam.','Kırmızı olunca ders mi dinlenmiyor?'],['Pazartesi giyersin o zaman!','Ne o öyle, ya? Doğru konuş!','Sen siyahla da dinlemiyorsun!'])]),
gz=('guzin',[('Çocuklar, burası düğün salonu mu?',['Daha zil çalmadı ki hocam.','Bir şarkılıktı hocam, bitiyordu.','Siz de gelin hocam, güzel çalıyor.'],['Ben girdiysem ders başlamıştır!','Tamam, bitti işte!','Geç yerine, şımarma!']),
 ('Şiir ne oldu, ezberledin mi?',['Evde biliyordum hocam, vallahi.','Yarın okusam olur mu?','Hangi şiir ya?'],['Evde herkes biliyor zaten!','Geçen hafta da yarındı!','Hangi şiirmiş! Otur, sıfır!'])]),
kt=('cafer',[('Zil çaldı, duymuyor musun?',['Hocam parasını verdim ama!','İki dakika hocam, yiyip geliyorum.','Herkes yiyor, bana gelince zil.'],['Çıkışta yersin, yürü!','Teneffüste aklın neredeydi?','Herkes sınıfta Onur! Bir sen buradasın!'])]),
sd=('sedat',[('Kim yazdı bunu?',['Küp işte hocam.','Biz geldiğimizde böyleydi hocam.','Emre yazdı hocam, ben yeni geldim.'],['Küpün içinde x karenin işi ne?','Elin yüzün tebeşir olmuş oğlum!','Arkadaşını da hemen sat!']),
 ('Yarın tahtaya sen kalkıyorsun.',['Hocam dün de ben kalktım ya!','Yarın yokum galiba hocam.','Bu nerede işime yarayacak hocam?'],['Dün de yapamadın çünkü!','Olursun, olursun.','ÖSS\'de Onur, ÖSS\'de!'])]))
L=[tuple(l.split('|')) for l in RAW.strip().split('\n')]
L+=[('and%d'%(i+1),'hazal',t) for i,t in enumerate(AND)]+[('andk%d'%(i+1),'crowd',t) for i,t in enumerate(AND)]
for k,(who,rs) in ARG.items():
    for r,(q,a,b) in enumerate(rs): L+=[(f'{k}{r+1}0',who,q)]+[(f'{k}{r+1}{i+1}','onur',t) for i,t in enumerate(a)]+[(f'{k}{r+1}{i+4}',who,t) for i,t in enumerate(b)]
if __name__=='__main__':
    import json,os,collections
    old=json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/voice/voice.json'))
    ids={l[0] for l in L}; print(len(L),'missing',set(old)-ids,'new',ids-set(old)); c=collections.Counter()
    for l in L: c[l[1]]+=len(l[-1])
    print(sum(c.values()),dict(c))
