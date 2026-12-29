"""Seed the knowledge base with fact sheets covering all 38 model classes.

Run from backend/ with the venv activated:
    python scripts\\seed_knowledge_base.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fitz

from app.database import SessionLocal, init_db
from app.models import Document
from app.services.ingestion import ingest_document

# (title, crop, content)
FACT_SHEETS = [
    ("Apple Scab", "apple",
     "Caused by the fungus Venturia inaequalis. Olive-green to black velvety spots appear on leaves and fruit; "
     "leaves may curl, yellow, and drop early. Fruit develops scabby, cracked lesions.\n\n"
     "Prevention: plant resistant varieties, rake and destroy fallen leaves each autumn, prune for better air "
     "circulation, and apply fungicide sprays starting at bud break in wet springs."),

    ("Apple Black Rot", "apple",
     "Caused by the fungus Botryosphaeria obtusa. Produces 'frogeye leaf spot' (small purple-bordered spots) on "
     "leaves, and fruit rot with concentric brown-to-black rings. Can also cause cankers on branches.\n\n"
     "Prevention: prune out dead wood and cankers, remove mummified fruit left on the tree, maintain tree vigor, "
     "and apply fungicides during the growing season."),

    ("Apple Cedar Apple Rust", "apple",
     "Caused by the fungus Gymnosporangium juniperi-virginianae, which requires a nearby juniper or cedar host to "
     "complete its life cycle. Bright orange-yellow spots form on leaves, sometimes leading to early defoliation.\n\n"
     "Prevention: remove nearby juniper/cedar trees where practical, plant resistant apple varieties, and apply "
     "fungicide in early spring when orange spore horns appear on junipers."),

    ("Apple - Healthy Leaf Care", "apple",
     "A healthy apple leaf is uniformly green with no spots, lesions, or discoloration.\n\n"
     "General care: water consistently at the base rather than overhead, apply balanced fertilizer in spring, "
     "prune annually for airflow and light penetration, and inspect regularly for early signs of disease or pests."),

    ("Blueberry - Healthy Leaf Care", "blueberry",
     "A healthy blueberry leaf is firm, green, and free of spots or wilting.\n\n"
     "General care: blueberries need acidic, well-drained soil (pH 4.5-5.5), consistent moisture without "
     "waterlogging, organic mulch to retain moisture and suppress weeds, and light annual pruning of old canes."),

    ("Cherry Powdery Mildew", "cherry",
     "Caused by the fungus Podosphaera clandestina. A white, powdery coating appears on leaves and young shoots, "
     "which may become distorted or stunted.\n\n"
     "Prevention: prune for good air circulation, avoid excess nitrogen fertilizer which encourages soft new "
     "growth, apply fungicide at the first sign of infection, and choose resistant varieties where available."),

    ("Cherry - Healthy Leaf Care", "cherry",
     "A healthy cherry leaf is smooth, green, and free of powdery coating or spotting.\n\n"
     "General care: ensure good drainage, prune to open the canopy for airflow, water at the base, and monitor "
     "closely during warm humid weather when powdery mildew risk is highest."),

    ("Corn Cercospora / Gray Leaf Spot", "corn",
     "Caused by the fungus Cercospora zeae-maydis. Rectangular, gray-to-tan lesions form parallel to the leaf "
     "veins, reducing the plant's photosynthetic area and yield potential.\n\n"
     "Prevention: rotate crops away from corn for at least one season, choose resistant hybrids, manage crop "
     "residue (the fungus survives in debris), and apply fungicide if disease pressure is high."),

    ("Corn Common Rust", "corn",
     "Caused by the fungus Puccinia sorghi. Small, reddish-brown, powdery pustules erupt on both leaf surfaces, "
     "sometimes merging to cover large areas.\n\n"
     "Prevention: plant resistant hybrids, avoid overly dense planting which raises humidity in the canopy, and "
     "apply fungicide if rust appears early and conditions favor rapid spread."),

    ("Corn Northern Leaf Blight", "corn",
     "Caused by the fungus Exserohilum turcicum. Long, cigar-shaped, gray-green to tan lesions form on leaves and "
     "can coalesce, causing significant leaf death.\n\n"
     "Prevention: plant resistant hybrids, rotate crops, manage infected residue through tillage, and apply "
     "fungicide at early disease onset in susceptible fields."),

    ("Corn - Healthy Leaf Care", "corn",
     "A healthy corn leaf is uniformly green with no lesions, rust pustules, or blighted areas.\n\n"
     "General care: ensure adequate nitrogen, maintain proper plant spacing for airflow, rotate crops yearly, and "
     "scout fields regularly, especially during humid periods."),

    ("Grape Black Rot", "grape",
     "Caused by the fungus Guignardia bidwellii. Brown circular spots with dark borders appear on leaves; "
     "infected berries shrivel into hard black 'mummies' that remain on the vine.\n\n"
     "Prevention: remove and destroy mummified berries and infected leaves, prune for airflow, maintain a "
     "consistent fungicide spray schedule from bud break through veraison, and practice good sanitation."),

    ("Grape Esca (Black Measles)", "grape",
     "Caused by a complex of wood-rotting fungi. Leaves show a distinctive 'tiger-stripe' pattern of yellow and "
     "brown between veins; berries may develop dark spots. It is a trunk disease with no cure once established.\n\n"
     "Prevention: avoid pruning in wet weather (wounds are infection points), remove and destroy severely "
     "infected vines or wood, and protect pruning cuts where practical."),

    ("Grape Leaf Blight (Isariopsis Leaf Spot)", "grape",
     "Caused by the fungus Pseudocercospora vitis (syn. Isariopsis). Angular brown spots develop on leaves, often "
     "leading to premature browning and leaf drop in humid conditions.\n\n"
     "Prevention: apply fungicide sprays during the growing season, manage canopy density for airflow, and "
     "remove fallen infected leaves at season's end."),

    ("Grape - Healthy Leaf Care", "grape",
     "A healthy grape leaf is green and uniform, without spotting, tiger-stripe patterns, or premature browning.\n\n"
     "General care: prune annually for canopy airflow, avoid overhead irrigation, remove fallen leaves and "
     "mummified fruit each season, and monitor closely during warm humid weather."),

    ("Orange Huanglongbing (Citrus Greening)", "orange",
     "A bacterial disease (Candidatus Liberibacter spp.) spread by the Asian citrus psyllid insect. Leaves show "
     "yellow shoots and a blotchy, asymmetric mottle; fruit is small, lopsided, and bitter. There is no cure.\n\n"
     "Prevention: control the psyllid vector with approved insecticides, remove and destroy infected trees to "
     "limit spread, and plant only certified disease-free nursery stock."),

    ("Peach Bacterial Spot", "peach",
     "Caused by the bacterium Xanthomonas arboricola pv. pruni. Small, dark, angular spots appear on leaves and "
     "may fall out leaving a 'shot hole' look; fruit develops pitted, sunken lesions.\n\n"
     "Prevention: plant resistant varieties, apply copper-based bactericide sprays, avoid overhead irrigation, "
     "and prune to improve air circulation."),

    ("Peach - Healthy Leaf Care", "peach",
     "A healthy peach leaf is smooth, green, and free of spotting or shot-hole damage.\n\n"
     "General care: water at the base, avoid wetting foliage, prune annually for airflow, and watch closely "
     "during wet spring weather when bacterial spot risk is highest."),

    ("Pepper Bacterial Spot", "pepper",
     "Caused by Xanthomonas campestris pv. vesicatoria. Water-soaked spots on leaves turn brown and scabby; fruit "
     "develops raised, scab-like lesions.\n\n"
     "Prevention: start with certified disease-free seed and transplants, avoid overhead watering, apply "
     "copper-based bactericides, and rotate crops away from peppers and tomatoes for at least a year."),

    ("Pepper - Healthy Leaf Care", "pepper",
     "A healthy pepper leaf is glossy green with no water-soaked spots or scabbing.\n\n"
     "General care: water at the soil level, space plants for airflow, use disease-free seed, and rotate "
     "planting locations each season."),

    ("Potato Early Blight", "potato",
     "Caused by the fungus Alternaria solani. Dark brown spots with concentric 'target' rings form on older, "
     "lower leaves first, spreading upward and causing defoliation.\n\n"
     "Prevention: rotate crops away from potatoes and tomatoes, remove volunteer plants, maintain balanced soil "
     "fertility (stressed plants are more susceptible), and apply fungicide if conditions favor disease."),

    ("Potato Late Blight", "potato",
     "Caused by the oomycete Phytophthora infestans. Dark, water-soaked lesions appear on leaves and spread "
     "quickly in cool, wet weather; white fungal growth may appear on the underside of leaves. Infected leaves "
     "often brown and die within days.\n\n"
     "Prevention: plant resistant varieties, apply protectant fungicides ahead of wet periods, avoid overhead "
     "irrigation, and remove and destroy infected plant debris promptly."),

    ("Potato - Healthy Leaf Care", "potato",
     "A healthy potato leaf is uniformly green without lesions, spotting, or wilting.\n\n"
     "General care: rotate crops yearly, avoid overhead watering, hill soil around stems to protect tubers, and "
     "scout regularly during cool, wet weather when blight risk is highest."),

    ("Raspberry - Healthy Leaf Care", "raspberry",
     "A healthy raspberry leaf is green and free of spotting, rust pustules, or wilting.\n\n"
     "General care: prune out old canes after fruiting, maintain good airflow between canes, water at the base, "
     "and mulch to retain soil moisture."),

    ("Soybean - Healthy Leaf Care", "soybean",
     "A healthy soybean leaf is green and trifoliate with no spotting or discoloration.\n\n"
     "General care: rotate crops, maintain balanced soil fertility, manage field drainage to avoid waterlogging, "
     "and scout regularly, especially in humid conditions."),

    ("Squash Powdery Mildew", "squash",
     "Caused by fungi such as Podosphaera xanthii. White, powdery patches form on leaves and stems, reducing "
     "photosynthesis and yield.\n\n"
     "Prevention: plant resistant varieties, space plants for good airflow, avoid excess nitrogen fertilizer, "
     "and apply fungicide (including organic options like sulfur or potassium bicarbonate) at first signs."),

    ("Strawberry Leaf Scorch", "strawberry",
     "Caused by the fungus Diplocarpon earlianum. Small purple spots appear on leaves and merge into larger "
     "blotches, giving leaves a scorched appearance; severe cases cause leaf death.\n\n"
     "Prevention: remove and destroy infected leaves after harvest, avoid overhead watering, choose resistant "
     "varieties, and apply fungicide if the disease is recurring."),

    ("Strawberry - Healthy Leaf Care", "strawberry",
     "A healthy strawberry leaf is green and trifoliate with no purple spotting or scorching.\n\n"
     "General care: water at the base, mulch with straw to reduce soil splash, remove old and infected foliage "
     "after harvest, and renew beds every few years."),

    ("Tomato Bacterial Spot", "tomato",
     "Caused by Xanthomonas species. Small, dark, water-soaked spots with yellow halos appear on leaves and "
     "fruit, sometimes merging into larger lesions.\n\n"
     "Prevention: use certified disease-free seed and transplants, avoid overhead watering, apply copper-based "
     "sprays, and rotate crops away from tomatoes and peppers."),

    ("Tomato Early Blight", "tomato",
     "Caused by the fungus Alternaria solani. Brown spots with concentric target-like rings form on older, lower "
     "leaves first, causing progressive defoliation from the bottom of the plant upward.\n\n"
     "Prevention: mulch to prevent soil splash onto leaves, rotate crops, remove infected lower leaves promptly, "
     "and apply fungicide during humid periods."),

    ("Tomato Late Blight", "tomato",
     "Caused by the oomycete Phytophthora infestans. Dark, water-soaked lesions spread quickly on leaves in "
     "cool, wet weather; white fungal growth may appear on the underside of leaves. Infected leaves often "
     "brown and die within days.\n\n"
     "Prevention: remove infected plant debris, avoid overhead watering, apply approved fungicides early, "
     "rotate crops, and choose resistant varieties where possible."),

    ("Tomato Leaf Mold", "tomato",
     "Caused by the fungus Passalora fulva (syn. Fulvia fulva). Yellow spots appear on the upper leaf surface "
     "with an olive-green to gray mold growing on the underside. Most common in humid greenhouse conditions.\n\n"
     "Prevention: improve ventilation and reduce humidity, avoid overhead watering, space plants for airflow, "
     "and use resistant varieties where available."),

    ("Tomato Septoria Leaf Spot", "tomato",
     "Caused by the fungus Septoria lycopersici. Small circular spots with dark margins and gray centers appear "
     "first on lower leaves, spreading upward and causing significant defoliation.\n\n"
     "Prevention: rotate crops, remove and destroy infected plant debris at season's end, avoid overhead "
     "watering, and apply fungicide if disease pressure is high."),

    ("Tomato Spider Mites (Two-Spotted Spider Mite)", "tomato",
     "Caused by the pest Tetranychus urticae. Leaves develop a fine yellow stippling and may show delicate "
     "webbing on the underside; damage is worse during hot, dry weather.\n\n"
     "Prevention: monitor regularly, avoid drought stress which favors mite outbreaks, use insecticidal soap or "
     "miticides when detected, and encourage natural predatory mites."),

    ("Tomato Target Spot", "tomato",
     "Caused by the fungus Corynespora cassiicola. Brown lesions with concentric rings form on leaves, similar "
     "in appearance to early blight, and can also affect stems and fruit.\n\n"
     "Prevention: rotate crops, remove infected plant debris, improve airflow through proper spacing and "
     "pruning, and apply fungicide if the disease is spreading."),

    ("Tomato Yellow Leaf Curl Virus", "tomato",
     "A viral disease transmitted by whiteflies. Leaves curl upward and turn yellow, and plants become stunted "
     "with reduced fruit set. There is no cure once a plant is infected.\n\n"
     "Prevention: control whitefly populations, plant resistant varieties, remove and destroy infected plants "
     "promptly, and use reflective mulches to deter whiteflies."),

    ("Tomato Mosaic Virus", "tomato",
     "A viral disease spread mechanically through contact (tools, hands, and sometimes tobacco products). "
     "Leaves show a mottled pattern of light and dark green, with stunted and distorted growth.\n\n"
     "Prevention: sanitize tools and hands between plants, plant resistant varieties, remove and destroy "
     "infected plants, and avoid handling plants after using tobacco products."),

    ("Tomato - Healthy Leaf Care", "tomato",
     "A healthy tomato leaf is uniformly green with no spotting, mottling, curling, or mold.\n\n"
     "General care: water at the base, mulch to prevent soil splash, stake or cage plants for airflow, rotate "
     "planting locations yearly, and scout regularly for early signs of disease or pests."),
]


def make_pdf_bytes(title: str, body: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(72, 72, 523, 770)
    page.insert_textbox(rect, f"{title}\n\n{body}", fontsize=11)
    data = doc.tobytes()
    doc.close()
    return data


def main():
    init_db()
    db = SessionLocal()
    try:
        for i, (title, crop, content) in enumerate(FACT_SHEETS, start=1):
            pdf_bytes = make_pdf_bytes(title, content)
            filename = title.lower().replace(" ", "_").replace("(", "").replace(")", "").replace(",", "") + ".pdf"
            document = Document(
                title=title,
                publisher="LeafLens knowledge base",
                filename=filename,
                status="processing",
            )
            db.add(document)
            db.commit()
            db.refresh(document)

            ingest_document(db, document, pdf_bytes, crop=crop)
            db.refresh(document)

            print(f"[{i}/{len(FACT_SHEETS)}] {title} ({crop}) -> {document.status}")
    finally:
        db.close()

    print("Done.")


if __name__ == "__main__":
    main()
