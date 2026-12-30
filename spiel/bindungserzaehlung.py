"""Erweiterte Begegnungen: je drei persönliche Geschichten pro Gefährte.

Die Texte sind Teil des örtlichen Nebenabenteuers, nicht der Hauptkampagne.
Typ- und Moment-ID, Antwortindex, Freischaltung und Belohnungen bleiben stabil.
Jede Erzählzeile besitzt einen Sprecher und eine passende, explizite Mimik
(-1 = Grundmotiv, 0/1 = individuelle gezeichnete Ausdrucksvarianten).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Erzaehlzeile:
    sprecher: str
    ausdruck: int
    text: tuple[str, str]


@dataclass(frozen=True)
class Erzaehlung:
    vor: tuple[Erzaehlzeile, ...]
    danach: tuple[tuple[Erzaehlzeile, ...], tuple[Erzaehlzeile, ...]]
    abschluss: tuple[Erzaehlzeile, ...]


def _zeilen(text: str) -> tuple[Erzaehlzeile, ...]:
    """Kompaktes, zweisprachiges Drehbuch mit eindeutiger Bildregie pro Zeile."""
    ergebnis = []
    for roh in text.strip().splitlines():
        if not roh.strip():
            continue
        rolle, mimik, de, en = (teil.strip() for teil in roh.split('|'))
        if rolle not in ('figur', 'du', 'erzaehlung') or int(mimik) not in (-1, 0, 1) or not de or not en:
            raise ValueError(f'Ungültige Begegnungszeile: {roh}')
        ergebnis.append(Erzaehlzeile(rolle, int(mimik), (de, en)))
    return tuple(ergebnis)


def _e(vor, a, b, abschluss) -> Erzaehlung:
    return Erzaehlung(_zeilen(vor), (_zeilen(a), _zeilen(b)), _zeilen(abschluss))


ERZAEHLUNGEN = (
    # AOI – Fürsorge, Grenzen und ein Ort, an den alle zurückkehren können.
    (
        _e('''
figur|-1|Vorsicht mit dem Licht. Die Schrift auf nassem Papier verschwindet, wenn es zu schnell trocknet.|Careful with the light. Writing on wet paper fades when it dries too quickly.
du|-1|Du erkennst die Boote alle?|You recognise all these boats?
figur|0|Am gläsernen Meer, wo ich aufwuchs, ließen die Menschen ihre Wünsche auf dem Wasser treiben. Ich lernte als Kind die Gezeiten an ihren Booten zu lesen.|At the glass sea, where I grew up, people set their wishes adrift. As a child I learned to read the tides from their boats.
figur|0|Mein erstes Boot trug nur das Wort Heimkehr. Es kam drei Tage später zurück. Auf einmal klang das Meer für mich nicht mehr wie ein Abschied.|My first boat carried just the word homecoming. It returned three days later. The sea suddenly stopped sounding like goodbye.
erzaehlung|-1|Aoi dreht das jüngste Boot behutsam um. An der Unterseite klebt eine kleine Feder.|Aoi carefully turns over the newest boat. A tiny feather clings underneath.
du|-1|Vielleicht erwartet irgendwo jemand genau dieses Boot.|Perhaps someone somewhere is waiting for this very boat.
figur|-1|Das denke ich auch. Früher wollte ich die Weltmeere allein erkunden. Jetzt wünsche ich mir, dass niemand zwischen zwei Ufern stecken bleibt.|I think so too. I once wanted to explore the seas by myself. Now I hope nobody ever gets stranded between shores.
figur|0|Aber nicht jede Nachricht gehört mir. Bei diesem Boot sollten wir überlegen, wie man einem Fremden helfen kann, ohne für ihn zu entscheiden.|But not every message belongs to me. With this boat, let's think how to help a stranger without deciding for them.
''', '''
erzaehlung|-1|Ihr stellt das Boot neben die anderen Fundsachen. Aoi hängt den Korb ein Stück tiefer, damit auch kleinere Anwohner ihn erreichen können.|You set the boat beside the other lost items. Aoi lowers the basket so shorter residents can reach it too.
figur|-1|Dann weiß jeder, wo er zuerst suchen kann. Manchmal ist Verlässlichkeit eine schönere Geste als ein großes Wunder.|Now everyone knows where to look first. Sometimes reliability is a lovelier gesture than a grand miracle.
''', '''
erzaehlung|1|Ihr schreibt eine kurze Nachricht für den Finder auf ein trockenes Blatt. Aoi faltet daraus ein Dach für das namenlose Boot.|You write a short message for the finder on a dry leaf. Aoi folds it into a roof for the nameless boat.
figur|1|Nicht die Richtung vorgeben, nur zeigen, dass jemand an ihn denkt. Das würde mir gefallen, wenn ich selbst unterwegs wäre.|Not choosing their direction, just showing someone cares. I'd like that if I were the one travelling.
''', '''
du|-1|Und wenn die Gezeiten es wieder hierherbringen?|And if the tides bring it back here?
figur|-1|Dann kennen wir den Weg bereits. Danke, dass du heute einen Teil meiner Arbeit mitgetragen hast.|Then we already know the way. Thank you for sharing a little of my work today.
'''),
        _e('''
figur|0|Die nördliche Brücke hat ihr Signal geschickt. Die südliche auch. Ich müsste zufrieden sein, aber meine Hand sucht schon wieder nach dem nächsten Eintrag.|The northern bridge sent its signal. So did the southern one. I should be satisfied, but my hand already reaches for the next entry.
du|-1|Du musst die Liste nicht halten, während du Tee trinkst.|You don't have to hold the list while you drink tea.
figur|0|Als ich am Meer älter wurde, kamen die Menschen zu mir, sobald ein Sturm aufzog. Irgendwann glaubte ich, jede Pause könnte jemandem schaden.|As I grew older at the sea, people came to me whenever a storm gathered. Eventually I believed every pause might harm someone.
erzaehlung|-1|Sie zieht die Schultern hoch, wie jemand, der eine schwere Tasche vergessen hat abzusetzen.|She raises her shoulders like someone who has forgotten to put down a heavy bag.
figur|-1|Yuki hat einmal gefrorene Wellen für mich beobachtet, als ich keine Stimme mehr hatte. Nicht, weil ich versagt hatte. Weil wir gemeinsam aufpassen konnten.|Yuki once watched frozen waves for me when I'd lost my voice. Not because I had failed. Because we could watch over things together.
du|-1|Hat es sich falsch angefühlt, als sie dir geholfen hat?|Did it feel wrong when she helped you?
figur|0|Zuerst ja. Später bemerkte ich, dass ich die Melodie der Gezeiten viel klarer hörte. Vielleicht verwechsle ich Anspannung mit Aufmerksamkeit.|At first, yes. Later I noticed I could hear the tides' melody much more clearly. Perhaps I confuse tension with attentiveness.
figur|-1|Ich bin froh, dass du aus der heutigen Begegnung keinen weiteren Auftrag machen willst.|I'm glad you don't want to turn today's meeting into another assignment.
''', '''
erzaehlung|1|Aoi schiebt die Liste unter die Bank. Als die Glocke erklingt, greift sie trotzdem danach, hält inne und lässt sie liegen.|Aoi slips the list beneath the bench. When the bell sounds she reaches for it anyway, pauses, and lets it be.
figur|1|Die Wache hört sie auch. Stell dir vor: Ein Klang, auf den ich nicht antworten muss.|The watch can hear it too. Imagine that: a sound I don't have to answer.
''', '''
erzaehlung|-1|Ihr geht die Liste ein letztes Mal zusammen durch. Aoi erklärt dir die zwei Zeichen, auf die wirklich geachtet werden muss.|You check the list together one last time. Aoi explains the two signs that actually need attention.
figur|1|Nur diese beiden. Alles andere kann warten. Es ist gut, meine Aufgabe einmal so klein werden zu sehen.|Only those two. Everything else can wait. It's nice to see my task become so small for once.
''', '''
figur|-1|Ich möchte eines Tages Reisen machen, bei denen ich nicht für jeden Windstoß zuständig bin.|Someday I want to travel without being responsible for every gust of wind.
erzaehlung|1|Aoi trinkt ihren Tee aus, noch bevor er kalt wird. Sie lächelt über diesen kleinen, unerwarteten Erfolg.|Aoi finishes her tea before it goes cold. She smiles at this small, unexpected success.
'''),
        _e('''
figur|-1|Das schiefe Boot ist meines. Ich kann die Richtung längerer Strömungen lesen, aber eine gerade Papierkante ist offenbar jenseits meiner Begabung.|The crooked boat is mine. I can read the direction of long currents, but a straight paper edge is apparently beyond my abilities.
du|-1|Es schwimmt trotzdem. Wir haben es vorhin ausprobiert.|It floats anyway. We tested it earlier.
figur|1|Stimmt! Ich habe inzwischen gelernt, dass etwas nicht perfekt sein muss, um jemanden nach Hause zu bringen.|True! I've learned by now that something needn't be perfect to bring someone home.
erzaehlung|-1|Sie zeigt dir eine kleine Karte: Der Sternensteg ist markiert, daneben zeichnen sich Wege zu mehreren Rastplätzen ab.|She shows you a little map: the starlit pier is marked, with paths leading to several resting places.
figur|-1|Mein Traum war früher, alle fünf Welten mit einem großen Strom zu verbinden. Jetzt denke ich eher an viele kleine sichere Ufer.|My old dream was to connect all five worlds with one great current. Now I think of many small, safe shores instead.
du|-1|Weil nicht jeder Mensch dieselbe Reise machen möchte.|Because not everyone wants to make the same journey.
figur|1|Genau. Unsere Gefährten haben ihre eigenen Ziele. Yuki hat das Archiv, Hana ihren Garten. Ich möchte nicht, dass Nähe ihre Wege kleiner macht.|Exactly. Our companions have goals of their own. Yuki has the archive, Hana her garden. I don't want closeness to make their paths any smaller.
figur|-1|Du hast zugehört, ohne mir eine Richtung vorzuschreiben. Deshalb möchte ich mit dir und den anderen ein nächstes kleines Ziel aussuchen.|You've listened without setting my course for me. That's why I'd like to choose our next little destination together with you and the others.
''', '''
erzaehlung|-1|Aoi markiert eine freie Bank am Steg. Neben das Zeichen zeichnet sie sieben kleine Lichtringe für die Gefährten.|Aoi marks an empty bench by the pier. Beside it she draws seven little rings of light for the companions.
figur|1|Dann soll dort jede Stimme Platz haben. Auch eine, die nur zuhören will.|Then every voice will have room there. Even one that only wants to listen.
''', '''
erzaehlung|1|Ihr zeichnet einen neuen Spazierweg auf der Karte ein. Er endet nicht an einer Pflichtstation, sondern an einem offenen Aussichtspunkt.|You draw a new walking trail on the map. Rather than ending at a duty post, it leads to an open lookout.
figur|1|Ein Weg ohne Auftrag – wie ungewohnt! Ich glaube, unsere Gefährten könnten das genießen.|A path without an assignment – how unusual! I think our companions might enjoy that.
''', '''
figur|-1|Danke. Ich freue mich darauf, als Freunde viele Geschichten am Ufer zu teilen.|Thank you. I look forward to sharing many stories on the shore as friends.
erzaehlung|1|Ihr befestigt die Karte am Geländer. Zwei Papierboote treiben nebeneinander davon, ohne aneinandergebunden zu sein.|You fasten the map to the railing. Two paper boats drift side by side, without being tied together.
'''),
    ),
    # YUKI – Neugier, unvollkommene Gegenwart und tiefe Freundschaft.
    (
        _e('''
figur|0|Nicht mit dem Fingernagel, bitte. Der Riss dort ist älter als dieses Regal, und ich möchte ihn nicht umbenennen müssen.|Not with your fingernail, please. That crack is older than this shelf, and I'd rather not have to rename it.
du|-1|Du gibst den Rissen Namen?|You give the cracks names?
figur|-1|Nur den hartnäckigen. Der dort heißt seit vielen Jahren Irrtum Nummer Drei. Mein erster Versuch, einen Kristall zu polieren.|Only the stubborn ones. That one has been called Mistake Number Three for years. My first attempt at polishing a crystal.
erzaehlung|0|Yuki hält ein Glasplättchen vor das Licht. Eine blasse Spiegelung wandert über ihre Finger.|Yuki holds a glass slide to the light. A pale reflection crosses her fingers.
figur|0|Als ich im gefrorenen Sternenarchiv zu arbeiten begann, glaubte ich, Erinnerungen müsse man vor allem bewahren. Dann stellte ich fest, dass ich sie auch verstehen wollte.|When I began working at the frozen Star Archive, I thought memories mostly needed preserving. Then I discovered I wanted to understand them too.
du|-1|Und ein Kristall kann auch etwas erzählen, das du noch nicht kennst?|And a crystal can tell you something you don't yet know?
figur|-1|Oh ja. Er ist nie mein Besitz, auch wenn ich seinen Schlüssel trage. Ich bin eher eine Bibliothekarin für Dinge, die nicht lesen können.|Oh yes. It is never my possession, even though I carry its key. I'm more a librarian for things that cannot read.
figur|0|Siehst du diese beiden Spiegelungen? Der Unterschied ist zu klein für einen Zufall, aber groß genug, um mich neugierig zu machen.|See those two reflections? The difference is too small to be chance, but large enough to make me curious.
''', '''
erzaehlung|0|Ihr flüstert abwechselnd. Ein Kristall antwortet auf die Tonhöhe, der andere bleibt still. Yuki zeichnet zwei kleine Wellenlinien.|You whisper in turn. One crystal responds to pitch while the other stays silent. Yuki draws two little wave shapes.
figur|1|Wir haben eine Frage beantwortet, ohne die nächste vorwegzunehmen. Herrlich. Ich hätte fast Lust auf ein zweites Experiment.|We've answered one question without pre-empting the next. Wonderful. I almost feel like doing a second experiment.
''', '''
erzaehlung|0|Ihr verschiebt das Lämpchen. Ein feiner violetter Ton wird sichtbar, als die Spiegelung in einen kühleren Winkel gerät.|You move the little lamp. A faint violet tint appears as the reflection meets a cooler angle.
figur|1|Das hatte ich nicht erwartet. Manchmal bringt ein anderer Blickwinkel wirklich mehr als ein weiteres Tabellenblatt.|I didn't expect that. Sometimes a different perspective really does offer more than another worksheet.
''', '''
figur|-1|Ich zeichne deinen Beitrag mit auf. Nicht als Besitzanspruch, sondern damit niemand glaubt, Wissen entstehe ganz allein.|I'll record your contribution too. Not as a claim of ownership, but so nobody imagines knowledge emerges entirely alone.
erzaehlung|1|Yuki reicht dir die Lupe zurück. Auf dem Notizzettel steht neben Irrtum Nummer Drei nun auch Entdeckung Nummer Eins.|Yuki hands you back the magnifier. Beside Mistake Number Three, the note now also reads Discovery Number One.
'''),
        _e('''
figur|0|Die beiden oberen Spitzen sind asymmetrisch. Auch der Winkel links ist… ach. Du schaust, als sollte ich einen ganzen Vortrag vermeiden.|The upper two points are asymmetrical. And the angle on the left is… oh. You're looking as though I should avoid giving an entire lecture.
du|-1|Ich würde gern wissen, ob er dir gefällt, bevor wir ihn vermessen.|I'd like to know whether you like it before we measure it.
figur|0|Im Archiv ist Veränderung ein Problem. Ein Kristall, den ich versehentlich umforme, könnte die Erinnerung eines anderen verlieren.|In the archive, change is a problem. A crystal I accidentally reshape might lose someone else's memory.
figur|-1|Ich glaube, ich habe diese Vorsicht auch auf Dinge übertragen, bei denen gar kein Schaden entstehen kann. Selbst auf eine Tasse Tee.|I think I applied that caution to things where no harm could occur. Even a cup of tea.
erzaehlung|1|Yuki betrachtet eure unregelmäßige Schneeflocke, dann schweift ihr Blick über die warme Terrasse.|Yuki examines your irregular snowflake, then looks across the warm terrace.
figur|1|Aoi und ich fanden am gläsernen Meer einmal einen Eisrand, der heilend wirkte. Er war ganz anders, als ich ihn erwartet hatte. Ich bin froh, dass ich ihn nicht korrigiert habe.|Aoi and I once found a healing edge of ice at the glass sea. It was nothing like I expected. I'm glad I didn't correct it.
du|-1|Dann gibt es einen Unterschied zwischen Sorgfalt und Perfektion.|Then there's a difference between care and perfection.
figur|0|Ein sehr unbequemer, interessanter Unterschied. Dieses kleine Stück Eis enthält keine fremde Erinnerung. Es könnte unsere Übung sein.|A very inconvenient, interesting distinction. This tiny piece of ice holds no one's memory. It could be our practice.
''', '''
erzaehlung|1|Yuki stellt das unregelmäßige Stück auf das Regal. Ein kleines Etikett verkündet: Versuch gelungen, Winkel verhandelbar.|Yuki places the uneven ice on the shelf. A little label declares: attempt successful, angles negotiable.
figur|1|Ich mag diese Aussage bereits mehr als meinen üblichen Katalogeintrag. Keine Sorge, ich werde nicht jedes Archivstück so beschriften.|I already like that more than my usual catalogue entry. Don't worry, I won't label every archive piece that way.
''', '''
erzaehlung|-1|Ihr formt noch eine Flocke, diesmal abwechselnd. Yuki verzichtet mitten in der Arbeit auf das Lineal.|You shape another flake, taking turns this time. Halfway through Yuki puts down her ruler.
figur|1|Sie ist anders, aber nicht richtiger. Jetzt haben wir zwei brauchbare Dinge, und keines musste das andere ersetzen.|It's different, but no more correct. Now we have two worthwhile things, and neither had to replace the other.
''', '''
figur|-1|Ich möchte lernen, Gegenwart zu bewahren, indem ich sie erlebe, nicht indem ich sie in Eis festhalte.|I want to learn to preserve the present by living it, not by freezing it.
erzaehlung|1|Sie schenkt euch beiden Tee ein. Zum ersten Mal heute bleibt das Notizbuch geschlossen.|She pours tea for you both. For the first time today, the notebook stays closed.
'''),
        _e('''
figur|-1|Hier ist eigentlich die Stelle für eine Katalognummer. Ich habe sie absichtlich leer gelassen.|This is usually where a catalogue number goes. I deliberately left it blank.
du|-1|Eine unbeschriftete Seite in deinem Archivbuch? Das hätte ich dir anfangs nicht zugetraut.|An unlabelled page in your archive ledger? I wouldn't have expected that from you at first.
figur|1|Ich auch nicht. Wer weiß, vielleicht katalogisiere ich bald das Unkatalogisierbare. Das wäre eine äußerst konsequente Inkonsistenz.|Neither would I. Who knows, perhaps I'll soon catalogue the uncataloguable. That would be a remarkably consistent inconsistency.
erzaehlung|-1|Sie legt zwei Lesezeichen auf den Tisch: auf einem eine kleine Karte, auf dem anderen ein glitzernder Stein.|She lays two bookmarks on the table: one carries a small map, the other a sparkling stone.
figur|0|Ich war lange gern allein mit meinen Erinnerungen. Dann merkte ich, dass andere Menschen ihnen etwas anderes entnehmen als ich. Das macht sie nicht weniger wertvoll.|For a long time I liked being alone with my memories. Then I noticed others drew different things from them than I did. That doesn't make them less valuable.
du|-1|Du möchtest, dass mehr Menschen das Archiv entdecken?|You want more people to discover the archive?
figur|-1|Ja. Nicht alles ist für jeden Blick bestimmt, aber ich könnte Menschen einladen, gemeinsam Fragen zu stellen. Aoi kennt die alten Geschichten, andere die Gebräuche ihrer Heimat.|Yes. Not everything is meant for every eye, but I could invite people to ask questions together. Aoi knows old stories; others know their homelands' customs.
figur|1|Und du hast mir gezeigt, dass eine Frage offenbleiben darf. Das ist eine seltene und sehr geschätzte Gabe unter Freunden.|And you've shown me that a question can remain open. That's a rare and much-appreciated gift between friends.
''', '''
erzaehlung|-1|Ihr wählt das Kartenlesezeichen. Yuki notiert eine Bitte um freiwillige Erinnerungsberichte und lässt genügend Platz für verschiedene Stimmen.|You choose the map bookmark. Yuki notes a request for voluntary accounts of memories and leaves plenty of room for different voices.
figur|1|Das soll kein einziges, alles richtigstellendes Buch werden. Lieber eine Sammlung, in der jede Geschichte ihren eigenen Platz behält.|It shouldn't become one book that corrects everything. Better a collection in which each story keeps its own place.
''', '''
erzaehlung|0|Ihr betrachtet den schimmernden Stein aus drei Lichtwinkeln. Yuki lächelt über die Farben, ohne eine davon zu bevorzugen.|You examine the shimmering stone from three angles of light. Yuki smiles at the colours without favouring a particular one.
figur|1|Heute schreiben wir nicht einmal eine Zahl dazu. Nur: gesehen, geteilt und für bemerkenswert befunden.|Today we won't even attach a number. Just: seen, shared and deemed remarkable.
''', '''
figur|-1|Die Tür zum Archiv steht dir für solche Gespräche offen. Danke für deine Freundschaft.|The archive door is open to you for conversations like these. Thank you for your friendship.
erzaehlung|1|Yuki lässt das Lesezeichen zwischen zwei leeren Seiten liegen. Die Geschichte muss heute nicht zu Ende geschrieben sein.|Yuki leaves the bookmark between two blank pages. The story doesn't have to be finished today.
'''),
    ),
    # HANA – eigenständig, warmherzig, pragmatisch im Garten.
    (
        _e('''
figur|1|Hier ist die Erde ein bisschen hart. Der Stein dort hält die Wand zusammen, also bleibt er. Ich suche keinen Ärger mit der Stadtverwaltung!|The soil is a little hard here. That stone holds the wall together, so it stays. I'm not looking for trouble with the city council!
du|-1|Was soll in die restliche freie Fläche?|What should grow in the remaining space?
figur|0|Das ist meine Lieblingsfrage. Als ich im Dorf der Kirschbäume die erste Astralblüte pflanzte, gab es auch keinen bequemen Platz dafür.|That's my favourite question. When I planted the first astral blossom in the cherry-tree village, there was no convenient spot for it either.
figur|-1|Kai erklärte mir später, dass ich nicht jeden Stein bekämpfen müsste. Ein Samen braucht nur seinen eigenen kleinen Weg zum Licht.|Kai later explained I didn't have to fight every stone. A seed only needs its own little path towards the light.
erzaehlung|1|Hana kniet am Beetrand, füllt vorsichtig eine Handvoll Erde hinein und zeigt dir mehrere kleine Samentütchen.|Hana kneels by the bed, carefully adds a handful of soil and shows you several little packets of seeds.
du|-1|Ist der Garten für die Leute aus Astral Haven?|Is the garden for the people of Astral Haven?
figur|0|Für sie auch. Aber ich möchte einen Ort, an dem Durchreisende ohne Erlaubnis anhalten dürfen. Blumenfragen sollten nicht bei einem Rathausformular anfangen.|For them too. But I want a place where travellers may stop without permission. Flower questions shouldn't begin with a town hall form.
figur|1|Ich weiß, es klingt klein neben all unseren Abenteuern. Aber ein Setzling ist einer der wenigen Wünsche, bei denen ich gleich heute etwas tun kann.|I know it sounds small beside all our adventures. But a seedling is one of the few wishes I can do something about today.
''', '''
erzaehlung|0|Ihr streut die Wildblumensamen in die vorbereiteten Lücken. Hana lässt einige Stellen für Pflanzen frei, die sich selbst ansiedeln wollen.|You scatter wildflower seeds into the prepared gaps. Hana leaves some spots open for plants that may settle by themselves.
figur|1|Die Überraschungsgäste gehören dazu. Vielleicht wächst zwischen unseren Blumen etwas, das wir beide noch nie gesehen haben.|Surprise guests belong here too. Perhaps something neither of us has ever seen will grow between our flowers.
''', '''
erzaehlung|0|Ihr legt die duftenden Kräuter nahe dem Weg an. Hana zerreibt ein Blatt zwischen den Fingern und bietet es dir zum Riechen an.|You plant fragrant herbs beside the path. Hana rubs a leaf between her fingers and offers it for you to smell.
figur|0|Wenn der Garten einmal richtig wächst, können alle ein bisschen davon mitnehmen. Das ist herrlich praktisch und schön!|Once the garden is really growing, everyone can take a little with them. That's beautifully practical and pretty!
''', '''
du|-1|Und die nächsten Samen?|And the next seeds?
figur|1|Die suchen wir ein anderes Mal gemeinsam aus. Jetzt gieße ich erst einmal unsere ersten. Danke für deinen Platz im Beet.|We'll choose those together another time. For now I'll water our first ones. Thank you for your place in the flowerbed.
'''),
        _e('''
figur|0|Siehst du? Vorhin stand hier Minze. Jetzt steht dort vielleicht Windmonster. Unser Regen hat eine exzellente Rechtschreibung.|See? This used to say mint. Now perhaps it says wind monster. Our rain has excellent spelling.
erzaehlung|1|Hana reibt vorsichtig ein Schild ab. Ein Teil der Farbe bleibt als dünner roter Bogen am Rand hängen.|Hana gently wipes a sign. Part of the paint remains as a thin red arc at the edge.
du|-1|Bist du enttäuscht, dass die Arbeit kaputtgegangen ist?|Are you disappointed that the work was ruined?
figur|1|Ein bisschen, ja. Früher hätte ich versucht, den ganzen Garten neu zu machen, damit niemand merkt, wie sehr mich solche Kleinigkeiten treffen.|A little, yes. I used to try to redo the entire garden so nobody would notice how much little things like this affected me.
figur|-1|Ich kann Menschen zum Lächeln bringen. Aber ich glaube manchmal, sie erwarten, dass ich auch dann lächle, wenn ich gerade ganz und gar nicht danach zumute bin.|I can make people smile. But sometimes I think they expect me to smile too, even when I don't feel like it at all.
du|-1|Du musst Regen nicht mögen, nur weil du gerne Blumen pflanzt.|You don't have to like rain just because you love planting flowers.
figur|1|Genau! Ich darf mich ärgern und später trotzdem lachen. Kai würde sagen, dass die Erde auch nach einem Gewitter Erde bleibt.|Exactly! I can get upset and still laugh later. Kai would say soil remains soil even after a storm.
figur|0|Jetzt möchte ich wissen, wie wir die Schilder retten. Nicht weil es jemand verlangt, sondern weil ich neugierig auf unser nächstes Muster bin.|Now I'd like to know how we save the signs. Not because anyone demands it, but because I'm curious about our next design.
''', '''
erzaehlung|1|Ihr lackiert erst ein altes Holzstück zur Probe. Hana wartet, bis es trocken ist, statt sofort alle Schilder damit einzustreichen.|You varnish an old piece of wood as a test. Hana waits for it to dry rather than immediately coating every sign.
figur|0|Na gut, Geduld ist heute meine neue Gartenausrüstung. Vielleicht baue ich sie irgendwann sogar fest ein.|All right, patience is my new gardening tool today. Perhaps one day I'll even install it permanently.
''', '''
erzaehlung|0|Ihr ergänzt die verwischten Bögen mit neuen Blättern. Kein Schild sieht aus wie das andere und doch erkennt man euren Garten sofort.|You add new leaves to the smudged arcs. No two signs look alike, yet your garden is instantly recognisable.
figur|0|So kann man sehen, dass der Regen hier war. Ich finde, ein Garten darf seine Vergangenheit ruhig zeigen.|Now you can see that the rain was here. I think a garden is allowed to show its past.
''', '''
figur|-1|Ich möchte mutig genug bleiben, um etwas Neues zu versuchen, auch wenn ich beim ersten Versuch traurig werde.|I want to stay brave enough to try something new, even if the first attempt makes me sad.
erzaehlung|0|Die neuen Schilder trocknen. Hana lehnt sich gegen die Bank und lässt mit dir gemeinsam die Sonne zurückkehren.|The new signs dry. Hana leans against the bench and lets the sunshine return beside you.
'''),
        _e('''
figur|0|Vorsichtig mit dem letzten Keks! Ich habe ihn wie eine Astralblüte geformt. Er hat sogar fast fünf Blätter.|Careful with that last biscuit! I shaped it like an astral blossom. It even has almost five petals.
du|-1|Das fehlende Stück schmeckt bestimmt genauso gut.|The missing bit must taste just as good.
figur|0|Ha! Das ist meine Art von Gebäckkritik. Weißt du noch, wie klein die ersten Samentüten waren?|Ha! That's my kind of baking critique. Remember how tiny those first seed packets were?
erzaehlung|1|Ein Bewohner nimmt am Weg einen Samen mit. Hana winkt ihm entgegen, dann zählt sie die offenen Blüten einmal nach.|A resident takes a seed by the path. Hana waves, then counts the open blossoms once more.
figur|-1|Ich wollte immer etwas wachsen lassen, das andere mit nach Hause nehmen können. Früher nahm ich jedes verwelkte Blatt persönlich. Jetzt gehört der Garten auch dem Wetter und den Gästen.|I always wanted to grow something others could take home. I used to take every wilted leaf personally. Now the garden belongs to the weather and the visitors too.
du|-1|Und zu dir gehört mehr als nur der Garten.|And there's more to you than this garden.
figur|1|Das musste ich erst lernen. Ich will nicht immer die Person sein, die anderen die Sonne zurückbringt. Manchmal möchte ich selbst eingeladen werden.|I had to learn that. I don't always want to be the one who brings sunshine back to others. Sometimes I want to be invited myself.
figur|-1|Deshalb habe ich heute diese zwei Plätze freigehalten. Eine neue, kleine Einladung: Wir entscheiden beide, wie der nächste Nachmittag aussehen darf.|That's why I kept these two seats today. A new little invitation: we both decide what our next afternoon can look like.
''', '''
erzaehlung|0|Ihr stoßt mit zwei Tassen auf euren Garten an. Hana macht eine Liste von Freunden, die sie gern zu einem offenen Picknick einladen würde.|You toast your garden with two cups. Hana makes a list of friends she'd like to invite to an open picnic.
figur|1|Ich bin froh, dass wir darüber so leicht sprechen können. Freundschaft ist für mich keine kleinere Form von Nähe.|I'm glad we can talk about this so easily. Friendship isn't a lesser kind of closeness to me.
''', '''
erzaehlung|0|Hana versteckt ihr Lächeln kurz hinter der Tasse, dann rückt sie den Picknickkorb näher zu dir.|Hana briefly hides her smile behind her cup, then moves the picnic basket closer to you.
figur|1|Ich möchte wirklich gern mit dir ausgehen. Wir können das langsam entdecken, und wenn sich jemand anders fühlt, reden wir darüber. Versprochen?|I'd genuinely like to go out with you. We can discover this slowly, and if either of us feels differently, we'll talk about it. Promise?
''', '''
figur|-1|Der Garten bleibt für alle offen. Aber dieser Augenblick gehört zu unserer Geschichte.|The garden stays open to everyone. But this moment belongs to our story.
erzaehlung|0|Die Blüten bewegen sich über dem Tisch. Ihr teilt den letzten Keks in zwei ungleiche, trotzdem sehr gute Hälften.|The blossoms stir above the table. You share the last biscuit in two uneven, still very good halves.
'''),
    ),
    # LUNA – Vertrauen in eigene Wahrnehmung, ohne aus Zeichen Befehle zu machen.
    (
        _e('''
figur|0|Hörst du, wie das zweite Glöckchen ein wenig tiefer klingt? Früher hätte ich sofort versucht, die beiden Noten als Nachricht zu deuten.|Do you hear how the second bell sounds a little lower? I used to try to interpret both notes as a message straight away.
du|-1|Vielleicht sind die Glöckchen einfach verschieden.|Perhaps the bells are simply different.
figur|-1|So einfach, nicht wahr? Als ich anfing, den Mond zu beobachten, war der Himmel voller Fragen. Das gefiel mir. Irgendwann glaubte ich, jede beantworten zu müssen.|So simple, isn't it? When I started watching the moon, the sky was full of questions. I liked that. Eventually I thought I had to answer them all.
erzaehlung|0|Luna hält die Karte gegen das Mondlicht. Man sieht mehrere feine Bleistiftspuren, die sie ausradiert hat.|Luna holds the map up to the moonlight. Several faint pencil marks are visible where she erased them.
figur|0|Seit dem Mondtor prüfe ich jedes Zeichen zweimal. Manchmal fürchte ich, dass selbst eine gute Absicht die Folgen eines Fehlers nicht leichter macht.|Since the Moon Gate, I've checked every sign twice. Sometimes I fear that even good intentions cannot ease the consequences of a mistake.
du|-1|Verantwortung zu übernehmen heißt nicht, dass du nie wieder etwas entscheiden darfst.|Taking responsibility doesn't mean you can never make a decision again.
figur|-1|Ich versuche, das zu glauben. Ich habe anderen Gefährten versprochen, nachzufragen, bevor ich einem rätselhaften Ruf folge.|I'm trying to believe that. I've promised the other companions I'll ask before following a mysterious call.
figur|1|Heute ist der Wind ganz ungefährlich. Es wäre schön zu erfahren, was du darin hörst, ohne dass wir die Welt retten müssen.|Today the wind is quite harmless. It would be lovely to know what you hear in it without us having to save the world.
''', '''
erzaehlung|-1|Ihr schweigt. Ein ferner Händler schließt seine Läden, Schritte hallen am Pflaster und die zwei Glocken vermischen sich mit der Stadt.|You fall quiet. A distant merchant closes his shutters, footsteps echo on the stones, and the two bells mingle with the city.
figur|-1|Ich hätte diese kleinen Geräusche beinahe überhört. Nicht alles, was leise ist, stammt aus einer anderen Welt.|I almost missed those little sounds. Not everything quiet comes from another world.
''', '''
erzaehlung|1|Luna notiert die Töne, ohne eine Bedeutung danebenzuschreiben. Neben der Melodie bleiben drei freie Notenlinien.|Luna writes down the notes without adding a meaning. Three blank staves remain beside the melody.
figur|1|Eine unvollständige Melodie macht mir keine Angst, wenn sie nicht gelöst werden muss. Vielleicht sammeln wir irgendwann die anderen Töne.|An unfinished tune doesn't frighten me when it needn't be solved. Perhaps someday we'll collect the other notes.
''', '''
figur|-1|Danke, dass du die Frage nicht für mich beantwortet hast. Das hilft mir mehr, als du vielleicht glaubst.|Thank you for not answering the question for me. That helps more than you might think.
erzaehlung|-1|Luna faltet die Karte und lässt das Windspiel weiterklingen.|Luna folds the map and lets the chimes keep sounding.
'''),
        _e('''
figur|0|Ich zeichne die Wegkreuzung schon zum vierten Mal. Nicht weil sie sich verändert hätte. Weil ich mich frage, ob ich sie beim nächsten Mal richtig sehe.|I'm drawing the crossroads for the fourth time. Not because it changed, but because I wonder whether I'll see it correctly next time.
du|-1|Du darfst eine Skizze machen, in der es nicht um Gefahr geht.|You're allowed to sketch something that isn't about danger.
figur|-1|Das klingt seltsam erholsam. Früher zeichnete ich Sternbilder, bevor ich überhaupt wusste, was eine Vorhersage war.|That sounds strangely restful. I used to draw constellations before I even knew what a prediction was.
erzaehlung|1|Unter der Stadtkarte schiebt Luna ein Blatt hervor, auf dem ein Tier mit eindeutig zu vielen Hörnern abgebildet ist.|From beneath the city map Luna pulls out a page featuring an animal with decidedly too many horns.
figur|1|Das war mein Mondhirsch. Ich mochte das Bild, bis mir jemand erklärte, die Sterne ergäben eigentlich eine Krabbe.|That was my moon deer. I liked it until someone told me those stars actually made a crab.
du|-1|Ich finde, der Mondhirsch verdient trotzdem einen Platz.|I think the moon deer deserves a place anyway.
figur|0|Vielleicht. Ren hat mir einmal gezeigt, dass Wachsamkeit nicht verlangt, überall Schatten zu sehen. Ich brauche noch Übung darin, auf dieser Karte mehr als Risiken zu erkennen.|Perhaps. Ren once showed me that watchfulness doesn't require seeing shadows everywhere. I still need practice noticing more than risks on this map.
figur|-1|Lass uns heute einen Ort aussuchen, den ich aus Vorfreude markiere, nicht aus Sorge.|Today let's choose a place I'll mark out of anticipation, not worry.
''', '''
erzaehlung|-1|Ihr zeichnet einen Weg an zwei belebten Plätzen vorbei. Luna lässt bei jeder Abzweigung Raum für eine alternative Route.|You draw a path past two busy squares. Luna allows room at each junction for another route.
figur|1|Rückkehr muss keine einzige richtige Richtung sein. Es reicht, wenn wir sie gemeinsam wiederfinden können.|Returning home needn't have only one correct direction. It's enough if we can find it together again.
''', '''
erzaehlung|1|Ihr markiert eine freie Terrasse ohne hohe Mauern. Luna zeichnet ihren Mondhirsch winzig an den Kartenrand.|You mark an open terrace without tall walls. Luna draws her moon deer tiny at the edge of the map.
figur|1|Ein Ort, an dem ich Sterne nicht entziffern muss. Ich hatte vergessen, dass sie auch einfach schön sein können.|A place where I don't have to decipher stars. I'd forgotten they can simply be beautiful.
''', '''
figur|-1|Ich will weiterhin eine Mondseherin sein. Aber ich möchte mir selbst erlauben, auch eine Zukunft zu haben, die ich nicht vorhergesehen habe.|I still want to be a moon seer. But I want to allow myself a future I didn't foresee.
erzaehlung|-1|Ihr zeichnet zusammen die Laterne ein. Ihr Licht ist nicht die Warnung vor einem Fehler, sondern ein Zeichen dafür, dass hier jemand willkommen ist.|Together you draw the lantern. Its light isn't a warning of a mistake, but a sign that someone is welcome here.
'''),
        _e('''
figur|1|Ich habe den Platz auf der Karte besucht. Die Sicht war sogar besser als gedacht. Natürlich habe ich das nicht kontrolliert, um eine Vorhersage zu bestätigen.|I've visited the spot on the map. The view was even better than expected. Naturally I wasn't checking to confirm a prediction.
du|-1|Du brauchst keinen Grund, dort noch einmal hinzugehen.|You don't need a reason to go there again.
figur|-1|Ich glaube, genau deshalb möchte ich dich fragen. Nicht weil eine Sternenkonstellation es verlangt. Weil ich deine Gesellschaft mag.|I think that's exactly why I want to ask you. Not because a constellation demands it. Because I enjoy your company.
erzaehlung|-1|Luna streicht mit dem Finger über die beiden Punkte auf der Karte. Zwischen ihnen ist kein Pfeil und kein Siegel eingezeichnet.|Luna traces the two dots on the map. There is no arrow or seal connecting them.
figur|0|Ich habe lange gedacht, dass Nähe bedeute, ständig zu wissen, was ein anderer Mensch braucht. Nach dem Tor fürchtete ich mich davor, noch einmal falschzuliegen.|For a long time I thought closeness meant always knowing what another person needed. After the gate, I was frightened of getting it wrong again.
du|-1|Du kannst mich fragen. Ich darf antworten, und wir können unsere Meinung ändern.|You can ask me. I can answer, and we can change our minds.
figur|1|Das ist beruhigend. Keine verschlüsselte Botschaft, keine vorherbestimmte Reise. Nur eine Einladung, die ich selbst aussprechen darf.|That's reassuring. No coded message, no predetermined journey. Just an invitation I get to voice myself.
figur|-1|Und wenn du einen anderen Abend möchtest, bleibe ich gern deine Gefährtin. Daran ändert eine Antwort nichts.|And if you'd prefer a different kind of evening, I'll gladly remain your companion. An answer won't change that.
''', '''
erzaehlung|-1|Luna lässt die zwei Punkte auf der Karte unverändert. Daneben schreibt sie in kleiner Schrift: gemeinsam Sterne sehen.|Luna leaves the two dots unchanged. Beside them she writes in tiny letters: watch stars together.
figur|1|Eine Freundschaft, in der wir Entscheidungen offen aussprechen können, ist etwas sehr Kostbares. Ich bin froh, dass wir sie haben.|A friendship where we can voice decisions openly is something precious. I'm glad we have it.
''', '''
erzaehlung|1|Luna legt die Karte verlegen zusammen. Dann öffnet sie sie noch einmal, als hätte sie etwas Wichtiges vergessen.|Luna folds the map shyly. Then she opens it again as if she'd forgotten something important.
figur|1|Ich möchte diese Verabredung auch. Wir müssen ihr keinen geheimen Sinn geben. Wenn wir uns Zeit lassen, kann selbst etwas Neues vertraut werden.|I want this date too. We needn't give it any secret meaning. If we take our time, even something new can grow familiar.
''', '''
figur|-1|Ich werde weiterhin Fehler machen. Vielleicht kann ich trotzdem eine gute Gefährtin sein, solange wir miteinander sprechen.|I'll continue to make mistakes. Perhaps I can still be a good companion as long as we speak with each other.
erzaehlung|-1|Luna rollt die Karte behutsam ein. Diesmal zeichnet sie vorher kein Zeichen für den nächsten Morgen.|Luna carefully rolls the map up. This time she doesn't draw a sign for the next morning first.
'''),
    ),
    # REN – Pflicht als Fürsorge, keine Selbstaufgabe.
    (
        _e('''
figur|-1|Die untere Schlaufe ist noch in Ordnung. Oben hat sich der Knoten gelockert. Zwei Minuten, dann ist die Torwache wieder gut beleuchtet.|The lower loop is still sound. The knot above came loose. Two minutes and the gate watch will be properly lit again.
du|-1|Mit zwei Händen mehr geht es vielleicht schneller.|Perhaps it'll be quicker with two more hands.
figur|0|Ich… ja, wahrscheinlich. Mein Ausbilder in der Abenddämmerungswache hätte gesagt, ich solle zuerst lernen, meinen eigenen Werkzeugkasten zu tragen.|I… yes, probably. My instructor in the twilight watch would have said I should first learn to carry my own toolbox.
erzaehlung|-1|Ren zieht den Werkzeugkasten mit dem Fuß näher heran. Darin liegen ordentlich gefaltete Riemen und ein völlig ungeordnetes Bündel Schnur.|Ren nudges the toolbox closer with his foot. Inside are neatly folded straps and a completely disordered bundle of cord.
figur|-1|Akio hat mir beim letzten Einsatz geholfen, einen schwankenden Übergang zu sichern. Danach stellte er mir dieselbe Frage wie du: Warum eigentlich nicht zusammen?|Akio helped me secure a swaying crossing on our last assignment. Afterwards he asked the same question you did: why not work together?
du|-1|Und was hast du ihm geantwortet?|And what did you tell him?
figur|0|Dass ich eine ausgezeichnete Ein-Mann-Strategie hätte. Er zeigte mir einen Riemen, den er während meiner Erklärung schon befestigt hatte.|That I had an excellent one-man strategy. He showed me a strap he'd already secured during my explanation.
figur|-1|Ein Ritter sollte wollen, dass alle heil heimkommen. Ich muss wohl lernen, dass ich in diesem Satz auch vorkomme.|A knight should want everyone to return safely. I suppose I need to learn that I'm included in that sentence too.
''', '''
erzaehlung|-1|Du hältst die Laterne ruhig. Ren zieht den Riemen durch die Öse und prüft das Gewicht erst, als ihr beide bereit seid.|You hold the lantern steady. Ren threads the strap through the eyelet and tests the weight only when both of you are ready.
figur|1|Das war schneller und sicherer. Ich kann die Befestigung überprüfen, wenn ich nicht zugleich den ganzen Gegenstand tragen muss.|That was quicker and safer. I can inspect the fitting when I'm not carrying the whole thing at the same time.
''', '''
erzaehlung|-1|Du befestigst den Riemen. Ren zeigt, wo er die Laterne abstützt, und wartet, bis du ihm das Zeichen zum Loslassen gibst.|You fasten the strap. Ren shows where he's supporting the lantern and waits until you signal that he can let go.
figur|1|Ich musste nicht einmal deinen Knoten kontrollieren. Du hast mir genau erklärt, was du tust. Ein guter gemeinsamer Ablauf.|I didn't even need to check your knot. You told me exactly what you were doing. A good shared routine.
''', '''
figur|-1|Wenn die Laterne brennt, sehen Heimkehrende den Weg. Das ist die Aufgabe. Nicht, wer die Arbeit ganz allein erledigt hat.|When the lantern burns, returning travellers see their way. That's the task. Not who finished the work entirely alone.
erzaehlung|1|Ren räumt den Werkzeugkasten auf. Die Schnur bleibt ein bisschen verheddert, und zum ersten Mal lässt er sie für morgen liegen.|Ren tidies the toolbox. The cord remains a little tangled, and for once he leaves it for tomorrow.
'''),
        _e('''
figur|0|Meine Wache ist beendet, die Ablösung zuverlässig. Eigentlich müsste ich zufrieden sein. Stattdessen zähle ich in Gedanken die Schwachstellen am Tor.|My watch is over, the relief reliable. I should be content. Instead, I'm counting the weak points at the gate in my head.
du|-1|Was hast du gern gemacht, bevor du Dienstpläne hattest?|What did you enjoy doing before you had duty rosters?
figur|-1|Ich habe Spielsteine aus Holz geschnitzt. Das war vor meiner Ausbildung. Zwei davon sahen so ähnlich aus, dass niemand sie unterscheiden konnte.|I carved game pieces from wood. That was before my training. Two looked so alike nobody could tell them apart.
figur|1|Akio würde behaupten, es sei ein sehr frühes Beispiel meiner ausgezeichneten Tarntechnik.|Akio would claim that was a very early example of my excellent camouflage technique.
erzaehlung|0|Ren setzt sich, rückt zuerst seine Handschuhe zurecht und lässt schließlich die Hände offen auf den Knien liegen.|Ren sits, adjusts his gloves first and finally lets his hands rest open on his knees.
figur|0|Während der Ausbildung war jeder freie Moment eine Gelegenheit, besser vorbereitet zu sein. Heute merke ich, dass ich dann nie wirklich frei bin.|During training every spare moment was an opportunity to prepare better. Today I realise I'm never actually free that way.
du|-1|Du darfst etwas tun, ohne darin der Beste werden zu müssen.|You're allowed to do something without having to become the best at it.
figur|-1|Das klingt vernünftig. Und merkwürdig schwer. Ich würde gern ausprobieren, wie eine gewöhnliche Pause für uns aussieht.|That sounds reasonable. And strangely difficult. I'd like to try what an ordinary break looks like for us.
''', '''
erzaehlung|1|Ihr stellt die alten Spielfiguren auf. Ren überlegt beim ersten Zug zu lange, dann entscheidet er sich bewusst für einen mutigen, nicht perfekten Zug.|You set out the old pieces. Ren thinks too long over his first move, then deliberately chooses a bold rather than perfect one.
figur|1|Das war vermutlich keine erstklassige Taktik. Immerhin hat sie mir Spaß gemacht. Ich schätze, das ist in diesem Spiel ebenfalls ein gültiges Ergebnis.|That was probably not first-rate tactics. At least I enjoyed it. I suppose that's a valid result in this game too.
''', '''
erzaehlung|-1|Ihr seht eine dicke Wolke über das Tor ziehen. Nach einer Weile beschreibt Ren darin ein Schiff, das er auf keinem Wachplan finden würde.|You watch a thick cloud drift over the gate. After a while Ren describes a ship in it that he wouldn't find on any duty roster.
figur|1|Ich hätte nicht gedacht, dass ich beim Nichtstun einmal etwas entdecken würde. Das ist… überraschend angenehm.|I hadn't thought I'd discover something by doing nothing. This is… surprisingly pleasant.
''', '''
figur|-1|Ich möchte ein guter Wächter bleiben, der auf Menschen achtet – und nicht nur ein müder Ritter, der seine Aufgaben durchhält.|I want to remain a good guard who looks after people, not merely a tired knight who endures his duties.
erzaehlung|1|Als die nächste Wachglocke erklingt, bleibt Ren sitzen. Es ist nicht seine Schicht. Er lächelt kurz über diese neue, einfache Erkenntnis.|When the next watch bell sounds, Ren stays seated. It isn't his shift. He smiles briefly at this new, simple insight.
'''),
        _e('''
figur|0|Ich habe den Zettel dreimal geschrieben. In der ersten Fassung klang er wie ein Einsatzbefehl. In der zweiten vergaß ich, was ich fragen wollte.|I wrote that note three times. The first version sounded like a mission order. In the second I forgot what I meant to ask.
du|-1|Und die dritte?|And the third?
figur|1|Die dritte ist hoffentlich verständlich. Akio hätte sie vermutlich mit einer Flamme verziert. Ich habe mich für einen Punkt entschieden.|Hopefully the third is understandable. Akio would probably have decorated it with a flame. I chose a full stop.
erzaehlung|-1|Ren schiebt den Zettel ein Stück näher. Die Schrift ist überraschend vorsichtig und persönlich.|Ren slides the note a little closer. The handwriting is surprisingly careful and personal.
figur|-1|Ich habe viel Zeit damit verbracht, anderen etwas zu versprechen: Schutz, einen sicheren Weg, eine Rückkehr. Ich sagte selten, was ich selbst gerne hätte.|I've spent a lot of time promising things to others: protection, a safe route, a return home. I rarely said what I'd like myself.
du|-1|Du kannst etwas wünschen, ohne es von jemandem zu verlangen.|You can want something without demanding it from someone.
figur|0|Genau das muss ich lernen. Unser gemeinsamer Nachmittag hat mir gefallen. Ich will nicht, dass eine Uniform daraus eine Pflicht für dich macht.|That's exactly what I need to learn. I enjoyed our afternoon together. I don't want a uniform to make it an obligation for you.
figur|-1|Deshalb frage ich dich hier, während ich außer Dienst bin. Du entscheidest ebenso frei wie ich.|That's why I'm asking you here, while I'm off duty. You get to decide as freely as I do.
''', '''
erzaehlung|1|Ren nickt langsam. Er faltet die Rückseite des Zettels auf, auf der noch Platz für ein freundschaftliches Treffen ist.|Ren slowly nods. He unfolds the back of the note, where there's still room for a friendly meeting.
figur|1|Ich danke dir für die klare Antwort. Ich hätte früher geglaubt, dass eine solche Frage die Freundschaft gefährdet. Sie hat sie für mich eher gefestigt.|Thank you for answering clearly. I used to think asking such a question endangered a friendship. To me it's strengthened ours instead.
''', '''
erzaehlung|0|Ren braucht einen Augenblick, bevor er antwortet. Er richtet sich nicht stramm auf, sondern erlaubt sich einfach zu lächeln.|Ren takes a moment before replying. Rather than standing to attention, he simply allows himself to smile.
figur|1|Ich wünsche mir dieses Date ebenfalls. Und wenn sich unser Gefühl ändert, reden wir darüber. Ich verspreche nicht, alles zu wissen. Nur zuzuhören.|I want this date too. And if our feelings change, we'll talk about it. I won't promise to know everything. Only to listen.
''', '''
figur|-1|Meine Rüstung muss mich nicht daran erinnern, für andere da zu sein. Dazu gehört auch, ihre Entscheidungen zu achten und eigene Wünsche zuzugeben.|My armour needn't remind me to be there for others. That also means respecting their decisions and admitting my own wishes.
erzaehlung|1|Ren steckt den Zettel ein. Das Schwert bleibt noch eine Weile neben der Bank stehen.|Ren puts the note away. The sword stays beside the bench for a while longer.
'''),
    ),
    # KAI – Bewahren als Weitergeben, nicht als Besitz oder starre Regel.
    (
        _e('''
figur|1|Das kleinere Blatt hat sieben Adern, das größere nur fünf. Dabei erwartete ich genau das Gegenteil. Meine Beobachtung braucht offenbar eine bessere Beobachtung.|The smaller leaf has seven veins and the larger only five. I expected precisely the opposite. My observation apparently needs a better observation.
du|-1|Vielleicht sind es zwei verschiedene Pflanzen?|Perhaps they're two different plants?
figur|1|Sehr gut möglich. Ich habe sie an verschiedenen Orten gefunden. Wenn wir ihnen voreilig denselben Namen geben, vergessen wir vielleicht den Unterschied.|Quite possible. I found them in different places. If we give them the same name too soon, we might forget the difference.
erzaehlung|-1|Kai legt ein Stück morscher Rinde neben den Korb. Darauf stehen kleine, sorgfältig eingeritzte Zeichen.|Kai places a piece of decaying bark beside the basket. Small, carefully carved symbols cover it.
figur|1|Ich lernte im alten Wald, die Geschichten der Bäume zu sammeln. Thorn lehrte mich, dass Erinnerung nicht endet, wenn ein Blatt fällt.|In the old forest I learned to collect the trees' stories. Thorn taught me remembrance needn't end when a leaf falls.
du|-1|Du sammelst also Erinnerungen, nicht bloß Pflanzen.|So you're collecting memories, not just plants.
figur|0|Ja. Wobei ich manche Dinge wohl ein wenig zu gründlich sammle. Hana hat einmal gefragt, ob der Katalog noch Platz für die Pflanzen lässt.|Yes. Although I probably collect some things a little too thoroughly. Hana once asked if the catalogue still left room for plants.
figur|-1|Ich möchte lernen, Wissen so zu bewahren, dass andere darin weiterdenken können. Vielleicht fangen wir mit diesen beiden Unbekannten an.|I'd like to preserve knowledge so others can build on it. Perhaps we can start with these two unknowns.
''', '''
erzaehlung|1|Ihr vergleicht die Blattränder und zeichnet die Adern einzeln ab. Kai setzt ein Fragezeichen neben beide vorläufigen Namen.|You compare the leaf edges and draw each vein. Kai places a question mark beside both provisional names.
figur|0|Sehr gut. Das Fragezeichen ist unser wichtigster Eintrag. Es lädt den nächsten Menschen ein, genauer hinzusehen.|Excellent. The question mark is our most important entry. It invites the next person to look closer.
''', '''
erzaehlung|1|Ihr zeichnet die Fundorte auf eine Karte. Kai lässt neben dem Fluss einen freien Platz für weitere Setzlinge.|You draw the places where they were found on a map. Kai leaves a space beside the river for more seedlings.
figur|0|Eine Geschichte darüber, wie sie hierherkamen. Wenn jemand später noch einen findet, muss unser Verzeichnis nicht von vorn beginnen.|A story of how they came here. If someone finds another later, our record needn't start all over again.
''', '''
figur|-1|Ich hätte die Pflanzen früher vielleicht sofort selbst benannt. Es gefällt mir, dass deine Gedanken und meine Beobachtungen heute nebeneinanderstehen.|I might once have named the plants immediately myself. I like how your thoughts and my observations sit side by side today.
erzaehlung|1|Kai beschriftet die zwei Töpfe. Beide bleiben absichtlich beweglich, damit sie an neue Plätze wachsen können.|Kai labels the two pots. Both are deliberately left movable so they can grow in new places.
'''),
        _e('''
figur|1|Ich habe drei mögliche Fassungen geschrieben. Die erste klingt wie eine Waldordnung. Die zweite besteht leider fast ausschließlich aus einem Waldordnungsfußnotenapparat.|I've drafted three versions. The first sounds like forest regulations. The second unfortunately consists mostly of footnotes to forest regulations.
du|-1|Was soll das Schild überhaupt bewirken?|What do you actually want the sign to accomplish?
figur|-1|Es soll einem Menschen sagen, dass die Samen für ihn da sind. Nicht, dass er einen Test über die richtige Behandlung der Samen bestanden haben muss.|It should tell someone the seeds are there for them. Not that they must pass a test on the correct treatment of seeds first.
erzaehlung|1|Kai klappt sein Notizbuch zu und betrachtet eine kleine Lücke in der Zaunreihe, durch die ein neuer Trieb wächst.|Kai closes his notebook and studies a small gap in the fence where a new shoot is growing.
figur|1|Im Wald lernen wir früh, bestimmte Dinge zu schützen. Ich verwechselte Schutz gelegentlich mit dem Gefühl, selbst über jede Veränderung bestimmen zu müssen.|In the forest we're taught early to protect certain things. Sometimes I confused protection with feeling I had to decide every change myself.
du|-1|Ein geschützter Garten kann trotzdem für Besucher offen sein.|A protected garden can still be open to visitors.
figur|0|Genau. Hana nimmt mich seit Jahren beim Wort, wenn ich ihr einen Spaten leihe. Wer weiß, wie viele Gärten dadurch inzwischen entstanden sind.|Exactly. Hana's taken me at my word for years whenever I've lent her a spade. Who knows how many gardens that's created by now.
figur|-1|Ich möchte, dass auch Fremde die Einladung verstehen. Nicht in meinen Fachbegriffen, sondern mit einem Satz, den man gern weiterträgt.|I want strangers to understand the invitation too. Not in my technical language, but through a sentence worth passing on.
''', '''
erzaehlung|-1|Ihr malt das Schild mit einem großen leeren Feld darunter, auf dem Besucher ihre eigenen Pflanzentipps hinterlassen dürfen.|You paint the sign with a large blank space beneath for visitors to leave gardening tips of their own.
figur|0|Eine offene Seite. Das ist viel nützlicher als meine Fußnoten. Bitte erzähl das nicht dem Notizbuch; es hat sich Mühe gegeben.|An open page. Far more useful than my footnotes. Please don't tell the notebook; it worked hard.
''', '''
erzaehlung|1|Ihr stellt neben das Schild eine kleine Schale für Beiträge. Niemand muss etwas hineintun, um einen Samen mitnehmen zu dürfen.|You place a small bowl for contributions beside the sign. Nobody has to put anything in to take a seed.
figur|0|Eine Einladung zum Teilen, kein Eintrittspreis. So kann selbst jemand ohne eigenen Garten etwas Gutes beitragen – oder einfach willkommen sein.|An invitation to share, not an admission fee. Even someone without a garden can contribute something good – or simply be welcome.
''', '''
figur|-1|Ein Wald voller Geschichten bleibt lebendig, wenn nicht nur seine Hüter sie erzählen. Ich würde gern eines Tages ein Archiv aus freien Gärten aufbauen.|A forest full of stories stays alive when its guardians aren't the only ones telling them. Someday I'd like to build an archive of open gardens.
erzaehlung|1|Kai schlägt den ersten Pfosten vorsichtig ein. Der neue Trieb bleibt auf der offenen Seite des Zauns.|Kai carefully drives in the first post. The new shoot stays on the open side of the fence.
'''),
        _e('''
figur|1|Dieser hier wächst in einem bemerkenswerten Winkel. Ich könnte ihm einen Stab geben. Andererseits scheint er mit seiner Richtung sehr zufrieden zu sein.|This one is growing at a remarkable angle. I could give it a stake. On the other hand, it seems very content with its direction.
du|-1|Vielleicht muss er nicht unbedingt der geradeste Baum sein.|Perhaps it needn't be the straightest tree.
figur|0|Eine verwegene botanische These! Ich mag sie. Früher hätte ich zuerst nachgelesen, wie ein ordentliches Exemplar auszusehen hat.|A daring botanical thesis! I like it. I used to read up first on how a proper specimen ought to look.
erzaehlung|1|Kai streicht mit einem Finger über das erste winzige Blatt. Dann rückt er den Topf so, dass Licht auf beide Seiten fällt.|Kai brushes a finger over the first tiny leaf. Then he moves the pot so the light reaches both sides.
figur|-1|Ich wollte lange zeigen, dass ich ein guter Waldwächter bin, indem ich alles richtig bewahre. Ich wusste nicht recht, was von mir übrig bleibt, wenn ich selbst etwas verändere.|For a long time I tried to show I was a good forest guardian by preserving everything correctly. I wasn't sure what would remain of me if I changed something myself.
du|-1|Die Dinge, die du gelernt hast, sind auch dann wertvoll, wenn du daraus etwas Neues machst.|The things you've learned are still valuable if you make something new with them.
figur|0|Das ist mittlerweile mein Lieblingsgedanke. Und ich merke, dass ich in deiner Gesellschaft gerne Fragen stelle, auf die es keine fertige Antwort gibt.|That's become one of my favourite thoughts. And I notice I enjoy asking questions with you that don't have ready-made answers.
figur|-1|Ich möchte diesen kleinen Baum nicht als Besitzzeichen pflanzen. Vielleicht als Erinnerung daran, dass zwei Menschen freiwillig Zeit füreinander finden können.|I don't want to plant this little tree as a mark of ownership. Perhaps as a reminder that two people can freely find time for one another.
''', '''
erzaehlung|-1|Ihr markiert einen Platz am offenen Gartenweg. Kai beschriftet das nächste freie Schild mit einer Einladung zur gemeinsamen Pflege.|You mark a spot beside the open garden path. Kai labels the next free sign with an invitation to tend it together.
figur|0|Ich bin froh über unsere Freundschaft. Ich glaube nicht, dass sie anders heißen muss, um wachsen zu dürfen.|I'm glad of our friendship. I don't think it has to be called something else in order to grow.
''', '''
erzaehlung|0|Kai schaut erst zum Topf, dann zu dir, und lacht leise über seine eigene Verlegenheit.|Kai looks first at the pot, then at you, and laughs quietly at his own shyness.
figur|-1|Das ist eine Einladung, die ich sehr gerne annehme. Ich möchte herausfinden, wie wir uns dabei fühlen, ohne eine Antwort für später festzulegen.|That's an invitation I'm very happy to accept. I want to discover how we feel about it without deciding the answer for later.
''', '''
figur|1|Was auch aus unserem Baum wird: Solange wir ihm Platz, Wasser und Licht lassen, haben wir heute schon etwas Gutes getan.|Whatever becomes of our tree, as long as we give it space, water and light, we've already done something good today.
erzaehlung|-1|Kai lässt den Topf zwischen euch stehen. Sein kleines, krummes Blatt reicht unbeirrt zur Sonne.|Kai leaves the pot between you. Its crooked little leaf reaches undaunted towards the sun.
'''),
    ),
    # AKIO – Kunsthandwerk, Wärme und Mut ohne ständige Beweislast.
    (
        _e('''
figur|0|Die gute Nachricht zuerst: Alle sechs Gläser sind heil. Die weniger gute: Ich habe sieben Dochte zugeschnitten und bin überzeugt, dass einer sich heimlich vermehrt hat.|Good news first: all six jars survived. Less good: I cut seven wicks and I'm convinced one secretly multiplied.
du|-1|Vielleicht hast du beim Zuschneiden nicht mitgezählt.|Maybe you didn't count them as you cut them.
figur|1|Ein vernichtender Vorwurf. In der Stadt der leuchtenden Glut hätten sie gesagt, ich könne Feuer beherrschen, aber offenbar nicht bis sechs zählen.|A devastating accusation. Back in the City of Luminous Embers they'd have said I could master fire but apparently couldn't count to six.
erzaehlung|0|Akio hält den schiefen Docht gegen das Glas. Er betrachtet die Höhe sorgfältiger, als seine Witze vermuten lassen.|Akio holds the crooked wick against a jar. He studies its height more carefully than his jokes would suggest.
figur|-1|Damals waren die Leute beeindruckt, wenn ich etwas zum Brennen brachte. Irgendwann langweilte mich das. Es gibt so viele interessantere Dinge, die Wärme tun kann.|People there were impressed if I set something alight. Eventually I grew bored of it. There are far more interesting things warmth can do.
du|-1|Zum Beispiel eine Laterne für jemanden bauen, der spät heimkehrt.|Like making a lantern for someone returning late.
figur|1|Genau. Und wenn ich gut arbeite, bemerkt der Mensch am Abend vielleicht nicht einmal meine Magie. Er freut sich nur, dass der Weg hell ist.|Exactly. And if I do good work, that person may not even notice my magic in the evening. They're just happy the path is bright.
figur|0|Das Handwerk macht übrigens Spaß. Solange wir dem siebten Docht eine Aufgabe geben, bevor er Ansprüche auf eine eigene Werkstatt anmeldet.|Crafting is fun, by the way. As long as we give that seventh wick a job before it claims a workshop of its own.
''', '''
erzaehlung|0|Ihr nehmt ein kleines Ersatzglas und prüft, ob der Docht darin fest sitzt. Akio schreibt auf das Etikett: erste Hilfe für dunkle Ecken.|You take a little spare jar and check the wick sits securely. Akio labels it: first aid for dark corners.
figur|1|Eine Reserve einzuplanen ist gar keine schlechte Idee. Sag das nicht Ren. Er behauptet sonst, ich hätte heimlich seine Ausbildung absolviert.|Planning a spare isn't a bad idea at all. Don't tell Ren. He'll claim I secretly took his training course.
''', '''
erzaehlung|0|Ihr findet ein siebtes, leicht schiefes Glas. Akio passt den Docht an und stellt es mit seiner bunten Seite nach vorne.|You find a seventh, slightly lopsided jar. Akio adjusts the wick and turns its colourful side to the front.
figur|1|Da ist es, mein unverwechselbares Meisterstück! Es passt nirgendwo ganz hinein und macht deshalb die ganze Reihe interessanter.|Here it is, my unmistakable masterpiece! It doesn't quite fit anywhere and makes the whole string more interesting for it.
''', '''
figur|-1|Ich will noch viel lernen, wozu man Feuer verwenden kann, wenn gerade niemand kämpfen muss. Heute sind es sieben kleine Lichter.|I want to learn much more about using fire when nobody needs to fight. Today it's seven little lights.
erzaehlung|1|Akio stellt die Werkzeuge zufrieden weg. Die Lichterkette zeichnet warme Kreise auf das abendliche Pflaster.|Akio puts away his tools contentedly. The string of lights casts warm circles onto the evening stones.
'''),
        _e('''
figur|0|Schau: Der Topf wird gleichmäßig warm, und der Griff bleibt kühl. Niemand musste hinter mir mit einem Eimer Wasser stehen. Ein kleiner historischer Erfolg.|Look: the pot heats evenly and the handle stays cool. Nobody had to stand behind me with a bucket of water. A small historic success.
du|-1|Du klingst stolz darauf.|You sound proud of that.
figur|1|Bin ich auch. Früher wollte ich die größte Flamme im ganzen Viertel machen. Heute freue ich mich, wenn die Suppe nicht am Boden klebt.|I am. I used to want to make the biggest flame in the whole neighbourhood. Today I'm pleased when soup doesn't stick to the bottom.
erzaehlung|-1|Er senkt die Flamme mit einer ruhigen Handbewegung. Die Wärme wird gleichmäßiger, das Zischen verschwindet.|He lowers the flame with a calm movement of his hand. The warmth evens out and the hiss disappears.
figur|-1|In meiner Heimat dachten manche, eine Kraft sei nur nützlich, wenn sie alle anderen beeindruckt. Ich wollte lange beweisen, dass ich wenigstens darin gut sein konnte.|Some people back home thought a power was useful only if it impressed everyone else. For a long time I wanted to prove I could at least do that well.
du|-1|Hier muss niemand von einem warmen Essen beeindruckt sein. Er darf einfach froh sein, dass es da ist.|Nobody here has to be impressed by a warm meal. They're allowed simply to be glad it exists.
figur|0|Das gefällt mir. Man kann Menschen helfen, ohne danach einen besonderen Platz am Tisch zu verlangen.|I like that. You can help people without asking for a special seat at the table afterwards.
figur|-1|Also, Kochpartner: Welches Gericht würde heute jemandem wirklich guttun? Der große Flammenkünstler steht zur Verfügung.|So, cooking partner: what dish would truly do someone good today? The great flame artisan is at your service.
''', '''
erzaehlung|0|Ihr lasst Kräuter in heißem Wasser ziehen. Akio testet die Temperatur und schenkt den Tee in kleine Tassen für die ausruhende Wache.|You steep herbs in hot water. Akio checks the temperature and pours the tea into small cups for the resting watch.
figur|1|Ein warmer Tee für kalte Finger. Das ist tatsächlich nützlicher als ein Funkenregen. Und er hat sehr viel weniger dramatische Nebenwirkungen.|Warm tea for cold fingers. That's genuinely more useful than a shower of sparks. And it has far less dramatic side effects.
''', '''
erzaehlung|0|Ihr rührt die Suppe gemeinsam, bis sie duftet. Akio schiebt zwei Schüsseln zur Seite und schreibt für Heimkehrende ein Willkommen auf ein Schild.|You stir the soup together until fragrant. Akio sets two bowls aside and writes welcome, travellers on a sign.
figur|1|Nichts angebrannt! Es ist mir ein Fest, dass du diese Sensation mit mir erlebst. Morgen bin ich hoffentlich zu Recht wieder genauso langweilig.|Nothing burned! What a celebration to share with you. Tomorrow I hope I'll be equally boring for all the right reasons.
''', '''
figur|-1|Ich möchte eine Werkstatt, in der Menschen hereinkommen, weil ihre Dinge repariert werden sollen. Nicht, weil sie zusehen wollen, wie etwas in die Luft fliegt.|I want a workshop people enter because their things need fixing. Not because they want to see something go up in smoke.
erzaehlung|1|Akio stellt euch zwei Tassen auf den Tisch. Erst jetzt nimmt er sich die Zeit, selbst von dem warmen Getränk zu probieren.|Akio sets two cups for you both on the table. Only now does he take the time to taste the warm drink himself.
'''),
        _e('''
figur|1|Ich habe beide Lampen getestet, bei Wind, schrägem Wind und dem Blick eines sehr skeptischen Ritters. Sie funktionieren sogar dann.|I tested both lamps in wind, crosswind and the gaze of a very sceptical knight. They work even then.
du|-1|Du hast dir wirklich Mühe gegeben.|You really put effort into them.
figur|0|Ja. Diesmal wollte ich etwas machen, das nicht laut verkündet, wer es gebaut hat. Nur die Initialen, ganz klein am unteren Rand.|I did. This time I wanted to make something that didn't loudly announce who made it. Just the initials, tiny ones at the bottom edge.
erzaehlung|-1|Akio dreht seine Lampe um. Die Gravur ist etwas schief, aber die kleinen Flammen leuchten ruhig.|Akio turns his lamp around. The engraving is slightly crooked, but the little flames glow steadily.
figur|-1|Ich habe früher aus Angst gewitzelt, dass jemand merkt, wie ernst mir etwas ist. Wenn alle lachten, wusste ich wenigstens, dass gerade niemand enttäuscht war.|I used to joke out of fear someone might notice how seriously I cared. If everyone laughed, at least I knew nobody was disappointed right then.
du|-1|Du darfst etwas ernst meinen, auch wenn du dabei immer noch scherzt.|You're allowed to mean something seriously, even if you're still joking while you say it.
figur|1|Gut. Dann erspare ich dir zur Feier des Tages meine Rede über die sieben Vorzüge eines tadellos gegarten Abendessens.|Good. Then to celebrate I'll spare you my speech on the seven virtues of a flawlessly cooked dinner.
figur|-1|Ich verbringe gern Zeit mit dir. Nicht nur, wenn ich gerade einen spektakulären Beweis dafür liefern kann. Heute will ich das einfach sagen.|I enjoy spending time with you. Not only when I can supply some spectacular proof of it. Today I just want to say that plainly.
''', '''
erzaehlung|1|Akio schiebt dir die zweite Lampe zu. Er lässt beide Griffe frei, damit ihr sie später gemeinsam oder einzeln mitnehmen könnt.|Akio slides the second lamp towards you. He keeps both handles free, so you can carry them together or separately later.
figur|1|Freundschaftsessen klingt ausgezeichnet. Schön, dass wir uns nichts vormachen müssen. Eine ernste Einladung und trotzdem genug Platz für jeden dummen Witz.|Friendship dinner sounds excellent. It's lovely not having to pretend. A serious invitation and still enough room for every silly joke.
''', '''
erzaehlung|1|Akio lacht ungewohnt verlegen. Einen Moment lang sagt er nichts weiter, dann stellt er beide Lampen nebeneinander.|Akio laughs with unusual shyness. For a moment he says nothing more, then sets both lamps beside each other.
figur|-1|Ich freue mich wirklich auf dieses Date. Keine große Show, kein Test, ob ich beeindrucken kann. Wir schauen einfach, wie es sich für uns beide anfühlt.|I'm genuinely looking forward to this date. No big show, no test of whether I can impress you. We'll simply see how it feels for both of us.
''', '''
figur|-1|Das Beste an der Werkstatt hier ist vielleicht, dass ich endlich etwas bauen kann, das auch dann bleibt, wenn das Feuer erlischt.|Perhaps the best thing about this workshop is that I can finally build things that remain even when the fire goes out.
erzaehlung|1|Akio dreht die Dochte herunter. Auf dem Weg nach Hause reichen die beiden kleinen Lichter vollkommen aus.|Akio turns down the wicks. On the way home, the two little lights are more than enough.
'''),
    ),
)


def erzaehlung(typ: int, index: int) -> Erzaehlung:
    """Die unveränderte Typ-/Begegnungsnummer adressiert genau einen Text."""
    return ERZAEHLUNGEN[typ][index]
