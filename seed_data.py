"""Populate the local assessment database with fictional feedback using offline rules."""

import analyzer
import database

# Each row contains only student input: event, fictional name, optional rating, comment.
SAMPLES = (
    ("Python Workshop", "Nila Vale", 5, "The workshop content was excellent. I used the examples to write my first loop."),
    ("Robotics Talk", "Dev Linden", 5, "The speaker was helpful when I asked how the wheels stayed in sync."),
    ("Campus Design Forum", "Mira Fern", 4, "I enjoyed the comfortable seating in the venue during the panel."),
    ("Student Research Fair", "Ari Brook", 5, "The event was well organised. Registration took less than a minute."),
    ("Poetry Evening", None, 5, "Excellent!"),
    ("Film Discussion", None, 3, "It was OK."),
    ("Astronomy Meetup", "Tara Pine", None, "We met in the hall on Tuesday and counted six telescopes."),
    ("Design Critique", "Oren Lake", None, "I am still deciding what to make of it."),
    ("Electronics Lab", "Lina Marsh", 1, "The lab equipment was poor. Three computers failed before we could finish."),
    ("Data Visualisation Talk", "Ivo Reed", 2, "The presentation pace was too fast for me to copy the chart settings."),
    ("Debate Final", "Ena Moss", 2, "The venue was overcrowded. Our group had to stand for the final round."),
    ("Careers Panel", None, None, "The start was delayed and the schedule left ten minutes for questions."),
    ("Coding Clinic", "Ravi Gale", 3, "The examples were excellent, but the presenter rushed the last exercise."),
    ("Library Induction", "Uma Wren", 2, "The handout was not helpful when I tried to find the course materials."),
    ("Mapping Workshop", "Sol Birch", 4,
     "Our group spent the morning mapping the route between the library and the sports hall. "
     "The instructor used clear examples to explain how the scale changed from one map to another. "
     "After the break we compared our routes, revised the legend and traded maps with the group "
     "at the next table. I would keep that exercise because it helped us spot a missing landmark."),
)


def seed_feedback() -> tuple[int, int, int]:
    """Return the inserted, skipped and final database counts."""
    database.create_table()
    inserted = 0
    for event, name, rating, comment in SAMPLES:
        form = analyzer.validate_inputs(event, comment, student_name=name, rating=rating)
        result = analyzer.analyze_feedback(form["comments"], mode="mock")
        analysis = analyzer.validate_analysis(result)
        if database.add_feedback(**form, **analysis, skip_existing=True) is not None:
            inserted += 1
    return inserted, len(SAMPLES) - inserted, database.get_total_feedback()


if __name__ == "__main__":
    print(analyzer.MODE_LABELS["mock"])
    inserted, skipped, total = seed_feedback()
    print(f"Inserted: {inserted} | Skipped: {skipped} | Total records available: {total}")
