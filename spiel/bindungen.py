"""Living Bonds: sieben individuelle, optionale Gefährtenbeziehungen.

Die sieben Typ-IDs bleiben stabil. Begegnungen sind endlich, einmalige
Fortschrittsschritte statt wiederholbarer Belohnungsquellen. Alles funktioniert
offline und unabhängig vom Kampfrang, von Gold, Uhrzeit und Talentpunkten.
"""

from dataclasses import dataclass
from typing import Any
from spiel.spielmodi import SAISONEN, FESTIVAL_KOSTUEME, FESTIVAL_STUFEN, festival_fortschritt, festival_kostueme

# Level bezeichnet das erste bereits freigeschaltete Level. Die anfängliche
# Gruppe trifft man sofort, Ren und Akio vor Kapitel 4, Kai vor Kapitel 5.
_BEGEGNUNG_LEVEL = ((1, 2, 4), (1, 2, 4), (1, 2, 4), (1, 2, 4),
                    (4, 5, 7), (5, 6, 8), (4, 5, 7))
KOSTUEM_STUFE = 2
MAX_BINDUNGSSTUFE = 3
KOSTUEM_VARIANTEN = ("standard", "fest", "bindung")
# Aoi und Yuki behalten in der Hauptgeschichte ihre gegenseitige Zuneigung.
# Ihre Bindung mit dem Spieler ist bewusst eine tiefe Freundschaft.
ROMANTIK_TYPEN = frozenset((2, 3, 4, 5, 6))
Text = tuple[str, str]  # Deutsch, Englisch


@dataclass(frozen=True)
class Begegnung:
    titel: Text
    handlung: Text
    dialog: Text
    fragen: tuple[Text, Text]
    reaktionen: tuple[Text, Text]


@dataclass(frozen=True)
class Gefaehrte:
    profil: Text
    kostuem: Text
    ort: Text
    begegnungen: tuple[Begegnung, Begegnung, Begegnung]


GEFAEHRTEN = (
    Gefaehrte(
        ("Aufmerksame Gezeitenhüterin, die Verantwortung trägt, auch wenn sie selbst Ruhe braucht.",
         "Attentive guardian of tides who carries responsibility even when she needs rest herself."),
        ("Gezeitenseide", "Tidal Silks"), ("Sternensteg", "Starlit pier"), (
            Begegnung(("Boote im Abendlicht", "Boats at dusk"),
                ("Am Steg sortiert Aoi verlorene Papierboote. Du hältst die Laterne, während sie nach den Besitzern sucht.",
                 "At the pier, Aoi sorts lost paper boats. You hold the lantern while she looks for their owners."),
                ("„Die Gezeiten bringen vieles zurück. Was machen wir mit dem Boot ohne Namen?“",
                 "“The tides return many things. What shall we do with the boat without a name?”"),
                (("Bring es zum Fundkorb.", "Bring it to the lost-and-found basket."),
                 ("Legen wir eine Nachricht hinein.", "Let's leave a note inside.")),
                (("„Vorsichtig und verlässlich. Du denkst daran, dass jemand darauf wartet.“",
                  "“Careful and dependable. You remember someone might be waiting for it.”"),
                 ("„Eine kleine Hoffnung für einen unbekannten Reisenden. Das gefällt mir.“",
                  "“A little hope for an unknown traveller. I like that.”"))),
            Begegnung(("Eine Tasse ohne Auftrag", "Tea without a mission"),
                ("Aoi prüft zum dritten Mal die Liste der sicheren Übergänge. Du legst zwei Tassen auf das Geländer.",
                 "Aoi checks the list of safe crossings for the third time. You set two cups on the railing."),
                ("„Ich plane immer schon die nächste Welle. Heute würde ich gern einfach hier bleiben. Was meinst du?“",
                 "“I'm always planning for the next wave. Today I'd rather just stay here. What do you think?”"),
                (("Wir machen eine Pause.", "Let's take a break."),
                 ("Ich halte heute die Liste im Blick.", "I'll keep an eye on the list today.")),
                (("„Nur Tee und Wasser. Danke, dass du daraus nichts Größeres machen musst.“",
                  "“Just tea and water. Thank you for not making it into anything bigger.”"),
                 ("„Du übernimmst freiwillig? Dann darf ich wohl wirklich einmal durchatmen.“",
                  "“You're volunteering? I suppose I really can take a breath for once.”"))),
            Begegnung(("Eine neue Gezeitenspur", "A new tide trail"),
                ("Aoi faltet zwei Papierboote mit euren Namen. Eines ist etwas schief; sie muss darüber lächeln.",
                 "Aoi folds two paper boats with your names. One is a little crooked; she can't help smiling."),
                ("„Unsere Freundschaft ist mir wichtig. Wo sollen wir das nächste Mal zusammen mit unseren Gefährten anlegen?“",
                 "“Our friendship means a lot to me. Where should we meet our companions next time?”"),
                (("Am Sternensteg bleiben.", "Stay at the starlit pier."), ("Einen neuen Uferweg suchen.", "Find a new shoreline path.")),
                (("„Sehr gern. Ein Ort, an den wir als Freunde immer zurückkehren können.“",
                  "“Gladly. A place we can always return to as friends.”"),
                 ("„Ein kleiner Ausflug! Ich frage die anderen, ob sie mitkommen. Danke für deine Freundschaft.“",
                  "“A little outing! I'll ask the others if they'd like to join. Thank you for your friendship.”"))),
        )),
    Gefaehrte(
        ("Bedachte Kristallmagierin, neugierig, präzise und mit verstecktem trockenem Humor.",
         "Thoughtful crystal mage: curious, precise, and secretly possessed of a dry sense of humour."),
        ("Kristallarchivarin", "Crystal Archivist"), ("Sternenarchiv", "Star archive"), (
            Begegnung(("Der widerspenstige Kristall", "The stubborn crystal"),
                ("Zwei Kristalle im Archiv reflektieren verschiedenes Licht. Yuki schiebt dir eine Lupe zu.",
                 "Two crystals in the archive reflect different light. Yuki slides a magnifier towards you."),
                ("„Interessant. Einer scheint unsere Stimmen zu spiegeln. Wie prüfen wir das, ohne ihn zu beschädigen?“",
                 "“Interesting. One appears to reflect our voices. How do we test it without damaging it?”"),
                (("Wir flüstern nacheinander.", "Let's whisper one at a time."),
                 ("Wir vergleichen zuerst die Lichtfarbe.", "Let's compare the light colours first.")),
                (("„Kontrollierte Bedingungen. Sehr gut. Ich notiere: ausgezeichnete Assistenz.“",
                  "“Controlled conditions. Very good. My notes shall say: excellent assistance.”"),
                 ("„Eine Beobachtung vor dem Experiment. Das hätte ich selbst vorschlagen sollen.“",
                  "“An observation before the experiment. I ought to have suggested that myself.”"))),
            Begegnung(("Ein unvollkommenes Stück Eis", "An imperfect piece of ice"),
                ("Yuki lässt dich einen Schneekristall formen. Seine Spitzen werden ungleichmäßig; sie betrachtet ihn lange.",
                 "Yuki lets you shape a snow crystal. Its points turn out uneven; she studies it for a while."),
                ("„Im Archiv würde ich ihn aussortieren. Vielleicht bin ich heute weniger streng. Behalten oder neu versuchen?“",
                 "“At the archive I'd discard it. Perhaps I'll be less strict today. Keep it, or try again?”"),
                (("Behalten. Er erinnert an den Versuch.", "Keep it. It reminds us of the attempt."),
                 ("Nochmal, aber ohne Perfektionsdruck.", "Again, but no pressure to be perfect.")),
                (("„Nicht ideal, aber einmalig. Ich stelle ihn neben meine präzisesten Stücke.“",
                  "“Not ideal, but one of a kind. I'll place it beside my most precise pieces.”"),
                 ("„Ein Experiment ohne Ergebniszwang? Ungewöhnlich angenehm.“",
                  "“An experiment with no required outcome? Unusually pleasant.”"))),
            Begegnung(("Das ungeplante Kapitel", "The unwritten chapter"),
                ("Yuki lässt eine leere Seite im Archivbuch frei. Diesmal steht kein Datum darüber.",
                 "Yuki leaves a page blank in the archive ledger. This time there is no date above it."),
                ("„Ich mag unsere Gespräche. Im Archiv würde ich dir gern etwas zeigen. Was interessiert dich?“",
                 "“I enjoy our conversations. I would like to show you something in the archive. What interests you?”"),
                (("Eine Erinnerung der Stadt.", "A memory of the city."),
                 ("Ein Kristall mit einer ungewöhnlichen Farbe.", "A crystal with an unusual colour.")),
                (("„Dann frage ich Aoi, ob sie uns beim Lesen der Erinnerungen hilft. Sie kennt die frühesten Geschichten.“",
                  "“Then I'll ask Aoi to help us read the memories. She knows the earliest stories.”"),
                 ("„Abgemacht, wir sehen uns die Irissteine an. Danke, dass wir als Freunde diese Neugier teilen.“",
                  "“Agreed, we'll take a look at the iris stones. Thank you for sharing my curiosity as a friend.”"))),
        )),
    Gefaehrte(
        ("Herzliche, tatkräftige Blütenhüterin; findet selbst in kleinen Rückschlägen einen neuen Anfang.",
         "Warm, resourceful petal guardian who finds a fresh beginning even in small setbacks."),
        ("Blütenteezeremonie", "Blossom Tea Ceremony"), ("Blütenhof", "Blossom courtyard"), (
            Begegnung(("Ein Garten für Reisende", "A garden for travellers"),
                ("Hana sammelt Samen für einen öffentlichen Garten. Du hilfst ihr, zwischen den Pflastersteinen Erde zu finden.",
                 "Hana collects seeds for a public garden. You help her find soil between the paving stones."),
                ("„Ich will, dass sogar jemand auf der Durchreise eine kleine Blüte mit nach Hause nehmen kann. Womit fangen wir an?“",
                 "“I want even passing travellers to take a little blossom home. Where shall we start?”"),
                (("Mit robusten Wildblumen.", "With hardy wildflowers."),
                 ("Mit duftenden, bunten Kräutern.", "With fragrant, colourful herbs.")),
                (("„Genau! Die brauchen keine perfekte Erde, nur ein bisschen Platz.“",
                  "“Exactly! They don't need perfect soil, just a little space.”"),
                 ("„Wunderbar! Dann verrät schon der Duft, dass man willkommen ist.“",
                  "“Wonderful! Their scent will tell people they're welcome.”"))),
            Begegnung(("Der Regen darf bleiben", "Let the rain stay"),
                ("Ein Regenschauer hat Hanas frisch gemalte Pflanzenschilder verwischt. Sie stemmt die Hände in die Hüften und lacht.",
                 "A shower has smudged Hana's freshly painted plant labels. She plants her hands on her hips and laughs."),
                ("„Na gut, dann wird daraus eben etwas Neues. Malen wir die Schilder anders oder lassen wir die Farben verlaufen?“",
                 "“All right, we'll make something new. Shall we paint the labels differently or let the colours run?”"),
                (("Wir machen sie wasserfest.", "Let's make them waterproof."),
                 ("Die Farbspuren sehen wie Blüten aus!", "The streaks look like blossoms!")),
                (("„Klug. Dann halten sie auch dem nächsten Gewitter stand.“",
                  "“Smart. They'll survive the next thunderstorm too.”"),
                 ("„Stimmt! Sieh nur, der Regen hat mitgemalt. Das wird unser Muster!“",
                  "“You're right! Look, the rain was painting too. That'll be our design!”"))),
            Begegnung(("Das erste offene Beet", "The first open flowerbed"),
                ("Die ersten Blüten sind aufgegangen. Hana hat ein kleines Picknick vorbereitet und zwei Plätze unter einem Baum freigehalten.",
                 "The first flowers have opened. Hana has prepared a picnic and saved two spots beneath a tree."),
                ("„Mit dir macht sogar Umgraben Spaß! Wollen wir unser Picknick nächstes Mal als Freunde oder als Date wiederholen?“",
                 "“Even digging is fun with you! Next time, shall we have a friendship picnic or make it a date?”"),
                (("Auf unseren Freundschaftsgarten!", "To our friendship garden!"),
                 ("Ein Date unter den Blüten klingt schön.", "A date beneath the blossoms sounds lovely.")),
                (("„Abgemacht! Wir machen noch mehr Plätze frei, damit Freunde dazukommen können.“",
                  "“Deal! We'll make room for more friends to join us.”"),
                 ("„Oh! Dann bringe ich etwas besonders Leckeres mit. Ganz ohne Eile, versprochen.“",
                  "“Oh! I'll bring something especially delicious, then. No hurry, I promise.”"))),
        )),
    Gefaehrte(
        ("Eigentümlich stille Mondseherin; hinter ihren rätselhaften Bildern steckt der Wunsch, verstanden zu werden.",
         "Unusually quiet moon seer whose enigmatic images conceal a wish to be understood."),
        ("Mitternachtssternwarte", "Midnight Observatory"), ("Mondterrasse", "Moon terrace"), (
            Begegnung(("Zwei kurze Töne", "Two short notes"),
                ("Luna hört auf der Terrasse zwei Töne vom Windspiel. Auf einer kleinen Karte hat sie mögliche Wege eingezeichnet.",
                 "Luna hears two notes from the wind chime on the terrace. She's drawn possible paths on a small map."),
                ("„Nicht jeder Ton ist ein Zeichen. Was hörst du, wenn du keine Antwort suchst?“",
                 "“Not every sound is a sign. What do you hear when you're not looking for an answer?”"),
                (("Nur den Wind und die Stadt.", "Just the wind and the city."),
                 ("Eine Melodie, die noch nicht fertig ist.", "A melody that isn't finished yet.")),
                (("„Ein schöner Gedanke. Vielleicht muss heute nichts erklärt werden.“",
                  "“A lovely thought. Perhaps nothing needs explaining today.”"),
                 ("„Dann lassen wir die letzte Note offen, bis jemand sie spielen möchte.“",
                  "“Then we'll leave the final note open until someone wishes to play it.”"))),
            Begegnung(("Der Platz auf der Karte", "A place on the map"),
                ("Luna hat eine unbeschriftete Stelle auf ihrem Stadtplan. Eine kleine Laterne wäre dort gut sichtbar, schlägt sie vor.",
                 "Luna has an unlabelled spot on her city map. She suggests a small lantern would be visible there."),
                ("„Ich zeichne oft, was ich befürchte. Hilfst du mir, dieses Mal etwas zu zeichnen, auf das ich mich freue?“",
                 "“I often draw what I fear. Will you help me draw something to look forward to this time?”"),
                (("Zeichnen wir einen sicheren Heimweg.", "Let's draw a safe route home."),
                 ("Zeichnen wir einen Platz zum Sterneschauen.", "Let's draw a spot for stargazing.")),
                (("„Eine Karte für die Rückkehr. Ja. Die möchte ich gern bei mir tragen.“",
                  "“A map for returning. Yes. I'd like to carry that with me.”"),
                 ("„Dort müsste man für eine Weile gar nicht wissen, was morgen kommt.“",
                  "“There, for a little while, we wouldn't have to know what tomorrow holds.”"))),
            Begegnung(("Ein Stern ohne Vorzeichen", "A star without an omen"),
                ("Luna hat auf der Karte zwei Punkte neben dem neuen Platz eingezeichnet. Ihr Lächeln ist diesmal ganz unverstellt.",
                 "Luna has drawn two dots beside the new place on the map. This time her smile is entirely unguarded."),
                ("„Wenn du magst, sehen wir dort gemeinsam Sterne. Soll es ein Abend für Freunde sein, oder eine Verabredung?“",
                 "“If you'd like, we'll watch the stars there together. An evening for friends, or a date?”"),
                (("Ein Abend für Freunde.", "An evening for friends."),
                 ("Eine Verabredung, wenn du auch möchtest.", "A date, if you'd like that too.")),
                (("„Dann freue ich mich auf deinen Besuch. Kein Zeichen und keine Vorhersage nötig.“",
                  "“Then I look forward to your visit. No omen or prediction necessary.”"),
                 ("„Das möchte ich. Zum ersten Mal lieber einen Abend erleben, als ihn vorherzusagen.“",
                  "“I do want that. For once, I'd rather experience an evening than predict it.”"))),
        )),
    Gefaehrte(
        ("Pflichtbewusster Sternenritter; lernt, Stärke auch in Vertrauen, Fehlern und Ruhe zu finden.",
         "Duty-bound star knight learning to find strength in trust, mistakes and rest."),
        ("Dämmerungswache", "Twilight Watch"), ("Sternenwache", "Star watch"), (
            Begegnung(("Die lockere Laterne", "The loose lantern"),
                ("Ren überprüft am Tor die Befestigung einer schweren Laterne. Er hält sie mit einer Hand und sucht den passenden Riemen.",
                 "At the gate Ren checks the fitting of a heavy lantern. He holds it up with one hand while searching for the right strap."),
                ("„Ich wollte das allein erledigen. Aber du bist offenbar schneller mit der zweiten Hand. Wie teilen wir die Arbeit?“",
                 "“I meant to do this alone. But you appear to be faster with the spare hand. How shall we divide the work?”"),
                (("Ich halte die Laterne.", "I'll hold the lantern."),
                 ("Ich befestige den Riemen.", "I'll secure the strap.")),
                (("„Danke. So kann ich die Befestigung wirklich prüfen.“",
                  "“Thank you. Now I can properly check the fitting.”"),
                 ("„Sauberer Knoten. Ich glaube, ich hätte ihn genauso gemacht.“",
                  "“A neat knot. I believe I'd have done it the same way.”"))),
            Begegnung(("Die Wache tauscht sich ab", "Sharing the watch"),
                ("Ren hat nach seiner Wache eine Bank freigehalten. Es fällt ihm schwer, sich einfach hinzusetzen und die anderen arbeiten zu lassen.",
                 "Ren saved a bench after his watch. He finds it difficult simply to sit and let the others work."),
                ("„Mein Ausbilder hätte gesagt, Ruhe sei Zeitverschwendung. Wie würdest du diesen Nachmittag verbringen?“",
                 "“My instructor would have said rest was a waste of time. How would you spend this afternoon?”"),
                (("Mit einem ruhigen Brettspiel.", "With a quiet board game."),
                 ("Wir sehen beim Wolkenziehen zu.", "Let's watch the clouds drift by.")),
                (("„Ein Spiel? Das ist wenigstens eine Aufgabe. Warte, ich hole die Figuren.“",
                  "“A game? At least that's a task. Wait, I'll fetch the pieces.”"),
                 ("„Keine Aufgabe. Gut. Ich übe anscheinend noch, wie man das macht.“",
                  "“No task. Very well. It seems I'm still practising how to do that.”"))),
            Begegnung(("Die persönliche Einladung", "A personal invitation"),
                ("Ren setzt sein Schwert neben die Bank statt es auf dem Rücken zu behalten. Er reicht dir einen kleinen, handgeschriebenen Zettel.",
                 "Ren sets his sword beside the bench rather than keeping it on his back. He hands you a small handwritten note."),
                ("„Das ist kein Auftrag. Ich würde gern mit dir ausgehen, falls du das möchtest. Als Freund bleiben ist genauso in Ordnung.“",
                 "“This isn't an assignment. I'd like to go out with you, if you wish. Staying friends is just as all right.”"),
                (("Lieber als Freunde.", "I'd prefer to stay friends."),
                 ("Ich nehme deine Einladung als Date an.", "I accept your invitation as a date.")),
                (("„Verstanden. Unsere Freundschaft ist etwas, das ich nicht als selbstverständlich ansehe.“",
                  "“Understood. Our friendship is something I never take for granted.”"),
                 ("„Dann freue ich mich darauf. Ich bringe ausnahmsweise keinen Einsatzplan mit.“",
                  "“Then I look forward to it. For once, I won't bring a mission plan.”"))),
        )),
    Gefaehrte(
        ("Gelehrter Waldhüter mit einer geduldigen Beobachtungsgabe und unerwartet verspieltem Witz.",
         "Scholarly forest guardian with patient powers of observation and unexpectedly playful wit."),
        ("Smaragdkräuterkundiger", "Emerald Herbalist"), ("Saatgarten", "Seed garden"), (
            Begegnung(("Die Namen der Setzlinge", "Names of the seedlings"),
                ("Kai hat beim Heimweg einen Korb winziger unbekannter Setzlinge gesammelt. Du setzt dich mit ihm zu den Pflanzkübeln.",
                 "On his way home Kai collected a basket of tiny unknown seedlings. You sit with him beside the planters."),
                ("„Ihr eigentlicher Name ist mir entfallen. Geben wir ihnen bis zum Wachsen Namen nach Blättern oder nach ihren Fundorten?“",
                 "“Their true names escape me. Until they grow, shall we name them after their leaves or where we found them?”"),
                (("Nach den Blättern – so lernen wir sie kennen.", "After the leaves, so we get to know them."),
                 ("Nach den Orten – wie eine kleine Karte.", "After the places, like a little map.")),
                (("„Ausgezeichnet. Blattkunde statt wilden Ratens.“",
                  "“Excellent. Leaf study rather than wild guesswork.”"),
                 ("„Eine lebende Landkarte. Hana könnte sich darüber freuen.“",
                  "“A living map. Hana might enjoy that.”"))),
            Begegnung(("Kein Schild für den Wind", "No sign for the wind"),
                ("Kai möchte ein Schild für den Saatgarten schreiben, damit auch Anwohner Pflanzensamen mitnehmen können.",
                 "Kai wants to write a sign for the seed garden, so residents can also take seeds with them."),
                ("„Früher gehörte jeder Baum jemandem. Ich bin mir heute nicht sicher, ob das der richtige Gedanke ist. Was schreiben wir?“",
                 "“Every tree used to belong to someone. I'm not sure that's the right idea anymore. What shall we write?”"),
                (("Hier darf jeder etwas wachsen lassen.", "Everyone may grow something here."),
                 ("Nimm einen Samen, lass etwas Gutes da.", "Take a seed, leave something good.")),
                (("„Eine Einladung statt eines Besitzanspruchs. Das klingt nach einem Garten, den ich mag.“",
                  "“An invitation rather than a claim of ownership. That sounds like a garden I like.”"),
                 ("„Gut formuliert. Der Wind ist übrigens von der zweiten Hälfte befreit.“",
                  "“Well phrased. Incidentally, the wind is excused from the second half.”"))),
            Begegnung(("Ein Baum für später", "A tree for later"),
                ("Kai hat eine winzige Baumschule angelegt. Er reicht dir einen Topf mit einem besonders krummen Trieb.",
                 "Kai has started a tiny tree nursery. He hands you a pot with a particularly crooked shoot."),
                ("„Den würde ich gern mit dir pflegen. Freundschaft wäre mir lieb. Oder möchtest du das nächste Gießen als kleines Date verbringen?“",
                 "“I'd like to tend this one with you. Friendship would be dear to me. Or would you like our next watering to be a little date?”"),
                (("Unsere Freundschaft kann mitwachsen.", "Our friendship can grow with it."),
                 ("Ein kleines Gartendate klingt sehr gut.", "A little garden date sounds wonderful.")),
                (("„Dann pflanzen wir ihn dort, wo all unsere Freunde ihn sehen können.“",
                  "“Then we'll plant it where all our friends can see it.”"),
                 ("„Dann bin ich gespannt. Bäume lassen sich übrigens nicht zur Eile überreden. Wir auch nicht.“",
                  "“Then I'm looking forward to it. Trees can't be persuaded to hurry, by the way. Neither can we.”"))),
        )),
    Gefaehrte(
        ("Schlagfertiger Feuerkünstler, mutig und kreativ; möchte zeigen, dass seine Glut auch schützen und erschaffen kann.",
         "Quick-witted flame artisan, brave and inventive, eager to show that his fire can protect and create too."),
        ("Gluthandwerker", "Ember Artisan"), ("Laternenwerkstatt", "Lantern workshop"), (
            Begegnung(("Ein Docht zu viel", "One wick too many"),
                ("Akio versucht, aus sechs alten Gläsern eine Lichterkette zu bauen. Ein Docht hängt schief und er grinst verlegen.",
                 "Akio is trying to turn six old jars into a string of lights. One wick hangs crooked and he grins sheepishly."),
                ("„Theoretisch kann das gar nicht schiefgehen. Praktisch ... hast du eine Idee für den siebten Docht?“",
                 "“Theoretically, this can't go wrong. Practically... have you any ideas for the seventh wick?”"),
                (("Wir machen eine Ersatzlaterne daraus.", "Let's make it into a spare lantern."),
                 ("Ein siebtes Glas für dein Werk?", "A seventh jar for your masterpiece?")),
                (("„Vernünftig! Sie nennen mich ab jetzt bestimmt Akio den Vorsichtigen. Oder auch nicht.“",
                  "“Sensible! They'll surely call me Akio the Careful from now on. Or perhaps not.”"),
                 ("„Mein Werk? Das Wort gefällt mir. Los, wir finden ein Glas mit Stil!“",
                  "“My masterpiece? I like that word. Come on, we'll find a jar with style!”"))),
            Begegnung(("Wärme ohne Funken", "Warmth without sparks"),
                ("Akio richtet einen kleinen warmen Platz zum Essen ein. Du hilfst ihm, die Flamme zu regulieren, bis sie einen Topf sanft erwärmt.",
                 "Akio sets up a small warm place to eat. You help him regulate the flame until it gently heats a pot."),
                ("„Keine Explosion, kein Rauch. Ich weiß, überraschend. Was soll unser erstes Rezept sein?“",
                 "“No explosion, no smoke. I know, surprising. What should our first recipe be?”"),
                (("Süßer Tee für die Nachtwache.", "Sweet tea for the night watch."),
                 ("Eine warme Suppe für Heimkehrende.", "Warm soup for returning travellers.")),
                (("„Tee! Dann kann sogar Ren behaupten, es sei ein taktisches Heißgetränk.“",
                  "“Tea! Even Ren can pretend it's a tactical hot beverage.”"),
                 ("„Suppe. Endlich Feuer, das nach Zuhause schmeckt. Gute Idee.“",
                  "“Soup. Finally, a fire that tastes like home. Great idea.”"))),
            Begegnung(("Ein Funke ganz für uns", "A spark just for us"),
                ("Akio hat zwei kleine windgeschützte Lampen gefertigt. Eine trägt deine Initialen und eine seine.",
                 "Akio has made two small sheltered lamps. One bears your initials and the other his."),
                ("„Ich würde dich gern wieder zum Essen einladen. Rein freundschaftlich, oder wollen wir es ein Date nennen? Ganz deine Wahl.“",
                 "“I'd love to invite you to dinner again. Purely as friends, or shall we call it a date? Entirely your choice.”"),
                (("Freundschaftsessen!", "Friendship dinner!"),
                 ("Nennen wir es ein Date.", "Let's call it a date.")),
                (("„Perfekt. Schnapp dir eine Laterne. Wir haben noch viele Abende vor uns.“",
                  "“Perfect. Grab a lantern. We've got plenty of evenings ahead of us.”"),
                 ("„Wirklich? Dann lass mich nur versprechen, dass nichts anbrennt. Oder zumindest nichts Essbares.“",
                  "“Really? Then let me promise nothing will burn. Or at least nothing edible.”"))),
        )),
)


def _typ_gueltig(typ: object) -> bool:
    return type(typ) is int and 0 <= typ < len(GEFAEHRTEN)


def standard_bindungen() -> dict[str, dict[str, Any]]:
    """Standardzustand immer frisch erstellen (keine geteilten Listen)."""
    return {str(typ): {"stufe": 0, "antworten": [], "weg": "freundschaft", "kostuem": False}
            for typ in range(len(GEFAEHRTEN))}


def validiere_bindungen(werte: Any) -> dict[str, dict[str, Any]]:
    """Fehlende/fehlerhafte Einzelfelder alter Spielstände behutsam bereinigen.

    Stufen werden nur aus zusammenhängenden gültigen Antworten übernommen;
    kosmetische Freischaltungen sowie Beziehungspfad werden daraus abgeleitet.
    """
    standard = standard_bindungen()
    if not isinstance(werte, dict):
        return standard
    for k, ausgabe in standard.items():
        eintrag = werte.get(k)
        if not isinstance(eintrag, dict):
            continue
        stufe = eintrag.get("stufe", 0)
        antworten = eintrag.get("antworten", [])
        if type(stufe) is not int or not 0 <= stufe <= MAX_BINDUNGSSTUFE or not isinstance(antworten, list):
            continue
        for wert in antworten[:stufe]:
            if type(wert) is not int or wert not in (0, 1):
                break
            ausgabe["antworten"].append(wert)
        ausgabe["stufe"] = len(ausgabe["antworten"])
        ausgabe["weg"] = ("romantik" if int(k) in ROMANTIK_TYPEN and ausgabe["stufe"] == 3 and ausgabe["antworten"][2] == 1
                         else "freundschaft")
        ausgabe["kostuem"] = bool(ausgabe["stufe"] >= KOSTUEM_STUFE and eintrag.get("kostuem") is True)
    return standard


def bindung_stufe(daten: dict, typ: int) -> int:
    return daten.get("bindungen", {}).get(str(typ), {}).get("stufe", 0) if _typ_gueltig(typ) else 0


def bindung_weg(daten: dict, typ: int) -> str:
    return daten.get("bindungen", {}).get(str(typ), {}).get("weg", "freundschaft") if _typ_gueltig(typ) else "freundschaft"


def kostuem_frei(daten: dict, typ: int) -> bool:
    return _typ_gueltig(typ) and (bindung_stufe(daten, typ) >= KOSTUEM_STUFE or
           (daten.get("entwicklerprofil") is True and daten.get("entwickler_designs") is True))


def kostuem_aktiv(daten: dict, typ: int) -> bool:
    return (kostuem_frei(daten, typ) and daten.get("bindungen", {}).get(str(typ), {}).get("kostuem") is True)


def kostuem_varianten(typ: int) -> tuple[str, ...]:
    """Saisonkostüme sind eindeutig je Figur; bisherige IDs bleiben stabil."""
    return KOSTUEM_VARIANTEN + tuple(f"festival_{saison}" for saison in SAISONEN
            if any(figur == typ for figur, _ in festival_kostueme(saison)))


def kostuem_verfuegbar(daten: dict, typ: int, variante: str) -> bool:
    """Die Garderobe liest die bereits vorhandenen Freischaltungen."""
    if not _typ_gueltig(typ) or variante not in kostuem_varianten(typ):
        return False
    if daten.get("entwicklerprofil") is True and daten.get("entwickler_designs") is True:
        return True  # reine kosmetische Testfreigabe; keine Fortschrittsmarker
    if variante.startswith("festival_"):
        return festival_fortschritt(daten, variante[9:]) == FESTIVAL_STUFEN
    if variante == "fest":
        return daten.get("figuren_xp", {}).get(str(typ), 0) >= 90
    if variante == "bindung":
        return kostuem_frei(daten, typ)
    return True


def aktives_kostuem(daten: dict, typ: int) -> str:
    """Eindeutige Auswahl aus alten wie neuen Spielständen ohne Migration."""
    saisonal = daten.get("festival_kostueme", {})
    variante = saisonal.get(str(typ), "") if isinstance(saisonal, dict) else ""
    if isinstance(variante, str) and variante.startswith("festival_") and kostuem_verfuegbar(daten, typ, variante):
        return variante
    if kostuem_aktiv(daten, typ):
        return "bindung"
    if kostuem_verfuegbar(daten, typ, "fest") and typ in daten.get("kostueme", []):
        return "fest"
    return "standard"


def kostuem_bilddatei(typ: int, variante: str, gross: bool = False) -> str:
    """Alle Porträts wählen dieselbe Illustration für ein angelegtes Kostüm."""
    if isinstance(variante,str) and variante.startswith("festival_") and variante in kostuem_varianten(typ):
        saison = variante[9:]
        if FESTIVAL_KOSTUEME[saison][0] == typ:
            return f"festival_outfit_{saison}.jpg"
        # Die drei gelieferten Original-WebP-Dateien bleiben unverändert. Der
        # Figurtyp ist Bestandteil des Dateinamens; keine alte Grafik ersetzen.
        return f"festival_outfit_{saison}_{typ}.webp"
    if variante == "bindung":
        return f"bindung_{typ}.jpg"
    if variante == "fest":
        return f"kostuem_{typ}.jpg"
    return f"aktion_{typ}.jpg" if gross else f"figur_{typ}.jpg"


def begegnung_level(typ: int, index: int) -> int:
    if not _typ_gueltig(typ) or type(index) is not int or not 0 <= index < MAX_BINDUNGSSTUFE:
        raise ValueError("Unbekannte Begegnung")
    return _BEGEGNUNG_LEVEL[typ][index]


def begegnung_status(daten: dict, typ: int, index: int) -> str:
    level = begegnung_level(typ, index)
    stand = bindung_stufe(daten, typ)
    if index < stand:
        return "abgeschlossen"
    if index == stand and daten.get("freigeschaltet", 1) >= level:
        return "bereit"
    return "gesperrt"


def begegnung_verfuegbar(daten: dict, typ: int) -> bool:
    stand = bindung_stufe(daten, typ)
    return _typ_gueltig(typ) and stand < MAX_BINDUNGSSTUFE and begegnung_status(daten, typ, stand) == "bereit"


def begegnung_aenderbar(daten: dict, typ: int, index: int, antwort: int) -> bool:
    """Abgeschlossene Momente liefern keine weiteren Fortschrittsstufen.

    Ausschließlich die letzte, ausdrücklich romantische/freundschaftliche Wahl
    kann nachträglich im Dialog geändert werden; sie ist niemals irreversibel.
    """
    if not _typ_gueltig(typ) or type(index) is not int or not 0 <= index < MAX_BINDUNGSSTUFE:
        return False
    if type(antwort) is not int or antwort not in (0, 1):
        return False
    if begegnung_status(daten, typ, index) == "bereit":
        return True
    return (typ in ROMANTIK_TYPEN and index == 2 and bindung_stufe(daten, typ) == 3
            and daten["bindungen"][str(typ)]["antworten"][2] != antwort)


def begegnung_abschliessen(daten: dict, typ: int, index: int, antwort: int) -> None:
    if not begegnung_aenderbar(daten, typ, index, antwort):
        raise ValueError("Begegnung nicht verfügbar oder bereits abgeschlossen")
    eintrag = daten["bindungen"][str(typ)]
    if index == eintrag["stufe"]:
        eintrag["antworten"].append(antwort)
        eintrag["stufe"] += 1
    else:
        eintrag["antworten"][index] = antwort
    if index == 2:
        eintrag["weg"] = "romantik" if typ in ROMANTIK_TYPEN and antwort == 1 else "freundschaft"


def bindung_kostuem_aendern(daten: dict, typ: int) -> None:
    if not _typ_gueltig(typ) or not kostuem_frei(daten, typ):
        raise ValueError("Bindungskostüm noch nicht verfügbar")
    eintrag = daten["bindungen"][str(typ)]
    eintrag["kostuem"] = not eintrag["kostuem"]
    if eintrag["kostuem"]:
        # Das bereits vorhandene Festkostüm und das neue Bindungskostüm
        # sind aktive Kleidungsalternativen, keine miteinander stapelbaren Boni.
        daten["kostueme"] = [v for v in daten["kostueme"] if v != typ]
        daten.get("festival_kostueme", {}).pop(str(typ), None)
