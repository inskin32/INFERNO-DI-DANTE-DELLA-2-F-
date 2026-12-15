from virgilio import Virgilio

# 1. Inizializzazione (prima del game loop)
virgilio = Virgilio(x=100, y=100)

# 2. Nel tuo loop di aggiornamento (update)
virgilio.update(dante.x, dante.y)

# Esempio per attivare un dialogo quando premi un tasto:
if tasto_interazione_premuto and virgilio.is_near(dante.x, dante.y):
    avvia_dialogo_virgilio()

# 3. Nel tuo loop di disegno (draw)
virgilio.draw(screen)
