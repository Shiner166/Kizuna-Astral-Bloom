"""Vertraute Begrüßungen, die bereits gespielte Gespräche widerspiegeln.

Die Bindung entsteht ausschließlich über die bestehende Begegnungsmechanik.
Diese Textauswahl liest die Antworten des aktiven Profils, schreibt jedoch
weder einen Spielstand noch verändert sie eine gewählte Beziehung. Die
deutschen und englischen Fassungen sind bewusst individuell formuliert.
"""
from spiel.bindungen import ROMANTIK_TYPEN, validiere_bindungen

# Typ 0..6; Bindungsstufe 0..3; zwei Varianten mit deutscher/englischer Zeile.
_GRUESSE = (
    (  # Aoi – fürsorglich; sie lernt, Verantwortung zu teilen.
        (("Willkommen in Haven. Möge das Wasser dir einen sicheren Weg schenken.",
          "Welcome to Haven. May the water carry you safely."),
         ("Hallo! Wenn du dich umsehen möchtest, zeige ich dir gern den Steg.",
          "Hello! If you'd like to look around, I'll gladly show you the pier.")),
        (("Da bist du ja! Ich habe unser kleines Papierboot nicht vergessen.",
          "There you are! I haven't forgotten our little paper boat."),
         ("Schön, dich wiederzusehen. Bei dir sind die Dinge in guten Händen.",
          "Good to see you again. Things are in safe hands with you.")),
        (("Für dich steht schon eine Tasse bereit. Heute haben wir es nicht eilig.",
          "There's a cup waiting for you. We needn't hurry today."),
         ("Oh, willkommen zurück! Bei dir fällt es mir leichter, einmal loszulassen.",
          "Oh, welcome back! It's easier to let go when you're here.")),
        (("Willkommen zu Hause, mein Freund. Am Steg ist immer Platz für dich.",
          "Welcome home, my friend. There's always room for you at the pier."),
         ("Schön, dass du da bist! Zusammen finden wir immer den Weg zurück.",
          "I'm glad you're here! Together we'll always find our way back.")),
    ),
    (  # Yuki – leise, zunächst formal, später mit trockenem Humor.
        (("Guten Tag. Falls du die Chroniken suchst, ich kenne ihren Standort.",
          "Good day. If you're looking for the chronicles, I know where they are."),
         ("Hallo. Ich hoffe, du findest hier etwas Ruhe zum Nachdenken.",
          "Hello. I hope you find some peace to gather your thoughts.")),
        (("Ah, du schon wieder. Die Chronik ist heute weniger widerspenstig.",
          "Ah, it's you again. The chronicle is less stubborn today."),
         ("Willkommen zurück. Ich habe eine Seite markiert, die dich interessieren könnte.",
          "Welcome back. I've marked a page you might find interesting.")),
        (("Da bist du. Ich habe mir schon überlegt, was ich dir zeigen könnte.",
          "There you are. I've already thought of something to show you."),
         ("Deine Gesellschaft stört meine Konzentration erstaunlich wenig.",
          "Your company is remarkably good for my concentration.")),
        (("Hallo, mein vertrauter Freund. Setz dich. Ich habe auf dich gewartet.",
          "Hello, my trusted friend. Sit with me. I've been waiting for you."),
         ("Bei dir muss ich nicht jedes Schweigen erklären. Schön, dass du da bist.",
          "With you I needn't explain every silence. I'm glad you're here.")),
    ),
    (  # Hana – herzlich, blühender Enthusiasmus.
        (("Hallöchen! Willkommen zwischen unseren Blüten.",
          "Hello there! Welcome to our blossoms."),
         ("Schön, jemanden Neues zu treffen! Gefällt dir der Garten?",
          "Lovely to meet someone new! Do you like the garden?")),
        (("Huhu! Du bist wieder da! Unser kleines Gartenprojekt wächst und wächst.",
          "Hello! You're back! Our little garden project keeps on growing."),
         ("Schau mal, ich habe eine neue Blüte entdeckt. Du musst sie unbedingt sehen!",
          "Look, I've found a new blossom. You simply have to see it!")),
        (("Endlich bist du da! Ich habe dir wieder die schönsten Blüten aufgehoben.",
          "Finally, you're here! I've saved the prettiest blossoms for you again."),
         ("Warte, lass mich dir erzählen, was heute alles passiert ist!",
          "Wait, let me tell you everything that happened today!")),
        (("Mein lieber Freund! Jetzt fühlt sich der Garten gleich noch bunter an.",
          "My dear friend! Now the garden feels even brighter."),
         ("Komm, wir machen es uns gemütlich. Bei dir kann ich ganz ich selbst sein.",
          "Come on, let's get comfortable. With you I can truly be myself.")),
    ),
    (  # Luna – distanziert und rätselhaft, später ehrlich.
        (("Oh, ein neuer Gast. Mögen die Sterne dich freundlich empfangen.",
          "Oh, a new guest. May the stars greet you kindly."),
         ("Grüß dich. Nicht jede Antwort steht am Himmel, aber manche vielleicht.",
          "Greetings. Not every answer is written in the sky, but some may be.")),
        (("Wieder kreuzen sich unsere Wege. Langsam gefällt mir dieses Muster.",
          "Our paths cross again. I'm beginning to like this pattern."),
         ("Da bist du. Ich dachte an unsere kleinen Notizen.",
          "There you are. I was thinking of our little notes.")),
        (("Ah, du. Manchmal freue ich mich inzwischen auch ohne Vorzeichen.",
          "Ah, you. These days I'm sometimes happy without even needing an omen."),
         ("Die Sterne verraten mir viel. Deine Gesellschaft schätze ich auch ohne sie.",
          "The stars tell me much. I value your company even without them.")),
        (("Willkommen zurück, vertrauter Freund. Ich muss bei dir nichts verbergen.",
          "Welcome back, trusted friend. I need hide nothing with you."),
         ("Ich habe dich vermisst. Na siehst du, auch Luna kann so etwas sagen.",
          "I've missed you. See? Even Luna can say something like that.")),
    ),
    (  # Ren – pflichtbewusst, durch Vertrauen entspannter.
        (("Sei gegrüßt. Die Wege sind gesichert; du kannst dich frei umsehen.",
          "Greetings. The paths are secure; feel free to look around."),
         ("Willkommen. Falls du Unterstützung brauchst, sag Bescheid.",
          "Welcome. If you need assistance, let me know.")),
        (("Gut, dich wiederzusehen. Auf dein Wort kann ich mich verlassen.",
          "Good to see you again. I know I can trust your word."),
         ("Ah, da bist du. Heute lasse ich beim Training etwas Platz für dich.",
          "Ah, there you are. I'll make room for you during training today.")),
        (("Schön, dass du da bist. Bei dir kann ich die Wache einmal vergessen.",
          "I'm glad you're here. With you I can forget my watch for a moment."),
         ("Komm, setz dich. Ich denke, wir beide haben eine Pause verdient.",
          "Come, sit down. I think we've both earned a break.")),
        (("Willkommen zurück, mein Freund. Ich bin froh, dich an meiner Seite zu wissen.",
          "Welcome back, my friend. I'm grateful to have you by my side."),
         ("Alles ruhig. Gut. Dann bleibt uns Zeit, einfach miteinander zu reden.",
          "All is quiet. Good. Then we have time simply to talk.")),
    ),
    (  # Kai – geduldig, naturverbunden und praktisch.
        (("Willkommen. Achte bitte auf die jungen Pflanzen am Wegrand.",
          "Welcome. Please mind the young plants beside the path."),
         ("Hallo. Wenn du eine stille Ecke brauchst, der Garten ist offen.",
          "Hello. If you need a quiet corner, the garden is open.")),
        (("Da bist du wieder. Unsere Arbeit trägt langsam Früchte.",
          "You're back. Our work is slowly bearing fruit."),
         ("Ich habe einen Platz am Beet für dich freigehalten.",
          "I've kept a place for you by the flower bed.")),
        (("Ich habe frischen Tee aufgebrüht. Du kennst ja inzwischen meinen Geschmack.",
          "I've brewed fresh tea. You know my tastes by now."),
         ("Hallo! Mit dir vergeht selbst das Unkrautjäten wie im Flug.",
          "Hello! With you, even weeding feels like no time at all.")),
        (("Schön, dass du wieder da bist, Freund. Unser Platz im Garten wartet.",
          "Good to have you back, friend. Our spot in the garden awaits."),
         ("Ich genieße inzwischen sogar die Stille mit dir. Willkommen zu Hause.",
          "These days I even enjoy the silence with you. Welcome home.")),
    ),
    (  # Akio – temperamentvoll, aber lernt, sich verletzlich zu zeigen.
        (("Hey! Neu hier? Keine Sorge, heute brennt bestimmt nichts an!",
          "Hey! New here? Don't worry, nothing's going up in flames today!"),
         ("Willkommen! Das da ist mein Phönix. Er ist neugieriger als ich.",
          "Welcome! That's my phoenix. He's even more curious than I am.")),
        (("Hey, da ist ja mein Komplize für gute Ideen! Was machen wir heute?",
          "Hey, there's my partner in good ideas! What are we doing today?"),
         ("Mein Phönix hat dich wiedererkannt. Der merkt sich gute Gesellschaft.",
          "My phoenix recognised you. He remembers good company.")),
        (("Ha, endlich! Bei dir muss ich nicht dauernd den großen Helden spielen.",
          "Ha, finally! With you I don't always have to play the big hero."),
         ("Du bist zurück! Ich wollte dir unbedingt etwas zeigen. Ohne Feuerwerk, versprochen.",
          "You're back! I really wanted to show you something. No fireworks, promise.")),
        (("Willkommen zurück, bester Freund! Komm, ich hab einen Platz für dich reserviert.",
          "Welcome back, best friend! Come on, I've saved you a spot."),
         ("Ich bin echt froh, dass es dich gibt. Sogar mein Phönix stimmt zu!",
          "I'm genuinely glad you're here. Even my phoenix agrees!")),
    ),
)

# Diese alternativen Zeilen sind erst nach der ausdrücklichen Date-Wahl
# verfügbar. Einseitiges Flirten, bloße Stufen oder Wiederholungen reichen nicht.
_ROMANTISCHE_GRUESSE = {
    2: (("Da bist du endlich! Mein Herz hat gerade einen kleinen Hüpfer gemacht.",
         "There you are at last! My heart just skipped a little beat."),
        ("Ich habe uns eine ruhige Gartenecke gesucht. Nur für uns zwei, wenn du magst.",
         "I've found a quiet corner of the garden for us. Just the two of us, if you like.")),
    3: (("Meine liebste Konstellation ist wieder da. Ich habe dich vermisst.",
         "My favourite constellation has returned. I've missed you."),
        ("Ich bin froh, dass du bei mir bist. Keine Sterne, keine Rätsel. Nur wir.",
         "I'm glad you're here with me. No stars, no riddles. Just us.")),
    4: (("Willkommen zurück. Ich habe mich auf diesen Moment mit dir gefreut.",
         "Welcome back. I've been looking forward to this moment with you."),
        ("Da bist du. Ich bin heute nicht im Dienst. Wenn du magst, gehört der Abend uns.",
         "There you are. I'm off duty today. We can have the evening to ourselves, if you wish.")),
    5: (("Wie schön, dich zu sehen. Für uns beide wartet schon eine Kanne Tee.",
         "How lovely to see you. There's already a pot of tea waiting for us."),
        ("Ich habe an dich gedacht. Magst du einen Moment bei mir bleiben?",
         "I've been thinking of you. Would you like to stay with me for a while?")),
    6: (("Hey, mein Lieblingsmensch! Hättest du Lust auf einen kleinen Ausflug mit mir?",
         "Hey, my favourite person! Feel like going on a little trip with me?"),
        ("Ich habe dich vermisst. Diesmal keine große Show. Ich wollte einfach bei dir sein.",
         "I missed you. No big show this time. I just wanted to be with you.")),
}


def _bindung(daten, typ):
    return validiere_bindungen(daten.get("bindungen", {}))[str(typ)]


def begruessung_stufe(daten: dict, typ: int) -> int:
    """Liest nur zusammenhängend beantwortete Bindungsbegegnungen."""
    if type(typ) is not int or not 0 <= typ < len(_GRUESSE):
        return 0
    return _bindung(daten, typ)["stufe"]


def begruessung(daten: dict, typ: int, sprache: str, phase="tag", variante=0) -> str:
    """Lebendiger, aber stabiler Text: keine Zufallsauswahl im Renderer."""
    if type(typ) is not int or not 0 <= typ < len(_GRUESSE):
        typ = 0
    stand = _bindung(daten, typ)
    stufe = stand["stufe"]
    zeilen = _GRUESSE[typ][stufe]
    if typ in ROMANTIK_TYPEN and stand["weg"] == "romantik":
        zeilen = _ROMANTISCHE_GRUESSE[typ]
    # Tagsüber und abends kommen andere Varianten infrage. Die aufrufende
    # Oberfläche bestimmt einen stabilen Variantenschlüssel pro Besuch/Dialog.
    index = (variante + int(phase in ("abend", "nacht"))) % len(zeilen)
    return zeilen[index][0 if sprache == "de" else 1]
