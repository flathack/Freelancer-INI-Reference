"""Shared ship illustration and bilingual layer controls for the reference."""
def display(de, landing=False):
    modes = [
        ("cmp", "CMP", "Das sichtbare Modell. DA_archetype verweist auf die Datei." if de else "The visible mesh. DA_archetype points to the model file."),
        ("mat", "MAT", "Die Flügel nutzen dasselbe Material. Dt_name verweist auf die Textur." if de else "Both wings share a material. Dt_name identifies the texture."),
        ("sur", "SUR", "Die grünen Hüllen folgen den Bauteilen. Die Lücken bleiben frei." if de else "Green hulls follow the parts and leave the gaps open."),
        ("bad", "Zu groß" if de else "Oversized", "Die Kreuze liegen im leeren Raum. Hier würde die orange Hülle Treffer abfangen." if de else "The crosses mark empty space where the orange hull would catch hits."),
    ]
    switches = "".join(f'<button type="button" data-layer="{key}" aria-pressed="{str(key=="sur").lower()}" data-caption="{caption}">{name}</button>' for key, name, caption in modes)
    alt = "Schematische Draufsicht eines Raumschiffs" if de else "Schematic top view of a spacecraft"
    figure = f"""<figure class="viewer">
    <img width="640" height="400" src="../scout.svg#sur" alt="{alt}">
    <figcaption>{'Schema' if de else 'Diagram'} / SCOUT &nbsp; + &nbsp; {'Draufsicht' if de else 'Top view'}</figcaption>
    <div class="switches" hidden>{switches}</div>
    <p aria-live="polite">{modes[2][2]}</p></figure>"""
    if not landing:
        return figure
    return f"""<div class="feature"><div>
    <small>FLAtlas &nbsp; / &nbsp; {'Praxis' if de else 'Workshop'}</small>
    <h2>{'Wo trifft der Schuss?' if de else 'Where will a shot hit?'}</h2>
    <p>{'Vergleiche Modell, Material und Kollisionshülle. Schalte auf „Zu groß“ und sieh, wo ein Schuss im freien Raum hängen bleibt.' if de else 'Compare the mesh, material and collision hull. Switch to Oversized to see where a shot can hit empty space.'}</p>
    <a class="cta" href="help-atlas.sur-collision.html">{'SUR erstellen und prüfen' if de else 'Build and test a SUR'} &nbsp; ↗</a>
    </div>{figure}</div>"""
