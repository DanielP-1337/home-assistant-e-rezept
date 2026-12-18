"""Synthetic German notification examples, shared by both test suites."""

CASES = (
    ("neu", "Neues E-Rezept", "Sie haben ein neues E-Rezept erhalten.",
     "Neues E-Rezept erhalten"),
    ("angenommen", "Die Apotheke bearbeitet Ihr E-Rezept",
     "Die Apotheke hat Ihr E-Rezept angenommen und bearbeitet es.",
     "Apotheke bearbeitet das Rezept"),
    ("bereit", "E-Rezept bereitgestellt",
     "Ihr E-Rezept wurde von der Apotheke bereitgestellt.", "E-Rezept bereitgestellt"),
    ("abgelehnt", "E-Rezept von der Apotheke abgelehnt",
     "Die Apotheke hat Ihr E-Rezept abgelehnt.", "Apotheke hat das Rezept abgelehnt"),
    ("geloescht", "E-Rezept gelöscht", "Ein E-Rezept wurde gelöscht.", "E-Rezept gelöscht"),
    ("abgerufen", "Ihr E-Rezept wurde abgerufen",
     "Ihr E-Rezept wurde abgerufen.", "E-Rezept wurde abgerufen"),
)
