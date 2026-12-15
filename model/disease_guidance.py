"""Conservative, static symptom and care notes for PlantVillage class labels."""

from __future__ import annotations


GUIDANCE: dict[str, dict[str, str]] = {
    "Apple___Apple_scab": {
        "symptoms": "Olive to dark, scabby spots can appear on leaves and fruit; leaf spots may become darker and leaves can drop.",
        "prevention": "Remove fallen infected leaves, improve airflow with appropriate pruning, and avoid prolonged leaf wetness.",
        "treatment": "Remove affected fallen debris where practical. Ask a local extension specialist about locally registered control options and timing.",
    },
    "Apple___Black_rot": {
        "symptoms": "Leaf lesions may develop brown centers with darker margins; fruit can develop expanding, dark rot.",
        "prevention": "Prune out dead or cankered wood when appropriate and remove mummified fruit and infected debris.",
        "treatment": "Sanitize pruning tools and remove infected material safely. Confirm the diagnosis locally before applying any plant-protection product.",
    },
    "Apple___Cedar_apple_rust": {
        "symptoms": "Orange-yellow leaf spots may develop, sometimes with small raised structures on the leaf underside.",
        "prevention": "Monitor nearby susceptible host plants and choose locally recommended resistant varieties when replanting.",
        "treatment": "Confirm the disease and its alternate host locally; ask an extension specialist about appropriate seasonal management.",
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "symptoms": "White, powder-like fungal growth can appear on young leaves and shoots, with curling or distortion.",
        "prevention": "Maintain airflow, avoid excess nitrogen, and irrigate the root zone rather than wetting foliage.",
        "treatment": "Remove badly affected material where practical. Consult local guidance for crop- and season-appropriate controls.",
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "symptoms": "Long, narrow tan-to-gray lesions can form between leaf veins, often first on lower leaves.",
        "prevention": "Use locally recommended resistant hybrids, rotate crops, and manage infected crop residue.",
        "treatment": "Confirm in the field and seek local extension advice on whether management is warranted at the crop's growth stage.",
    },
    "Corn_(maize)___Common_rust_": {
        "symptoms": "Small raised rust-colored pustules can develop on both sides of corn leaves.",
        "prevention": "Use resistant hybrids where available and monitor crops early, especially during humid conditions.",
        "treatment": "Check disease severity and crop stage with local extension guidance before considering any control.",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "symptoms": "Long, cigar-shaped gray-green lesions can expand along corn leaves.",
        "prevention": "Choose locally recommended resistant hybrids and manage infected residue and crop rotation.",
        "treatment": "Seek local advice on severity and timing; do not apply fungicides solely from an image prediction.",
    },
    "Grape___Black_rot": {
        "symptoms": "Brown leaf spots may develop dark margins; berries can shrivel into dark, hard mummies.",
        "prevention": "Remove mummified berries and infected debris and keep the canopy open enough to dry.",
        "treatment": "Remove infected material and ask local viticulture or extension services for region-specific disease management.",
    },
    "Grape___Esca_(Black_Measles)": {
        "symptoms": "Leaves may show interveinal discoloration and berries may develop dark spotting; symptoms vary with cultivar and season.",
        "prevention": "Use clean planting material, avoid unnecessary large pruning wounds, and remove severely affected wood as advised locally.",
        "treatment": "Vine trunk disease diagnosis requires field assessment; consult a viticulture specialist before pruning or replacing vines.",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "symptoms": "Leaf spots may become brown and angular, sometimes leading to premature leaf drop.",
        "prevention": "Promote canopy airflow and remove infected fallen leaves where practical.",
        "treatment": "Confirm the cause locally and follow regional grape disease recommendations.",
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "symptoms": "Leaves may show asymmetric blotchy mottling and fruit can be small, misshapen, or unevenly colored.",
        "prevention": "Use certified planting material and monitor for local citrus psyllid and quarantine guidance.",
        "treatment": "There is no image-based confirmation here. Contact the local plant-health authority or citrus extension service promptly.",
    },
    "Peach___Bacterial_spot": {
        "symptoms": "Small water-soaked leaf spots can darken and drop out, leaving a shot-hole appearance; fruit can be spotted.",
        "prevention": "Use locally recommended resistant varieties, clean planting stock, and avoid moving infected plant material.",
        "treatment": "Bacterial diseases can resemble other problems. Get local confirmation and follow registered-control guidance.",
    },
    "Pepper,_bell___Bacterial_spot": {
        "symptoms": "Small dark, sometimes water-soaked leaf spots may develop yellow margins; fruit can have raised scabby spots.",
        "prevention": "Use clean seed and transplants, rotate crops, and avoid working plants while foliage is wet.",
        "treatment": "Remove heavily affected material where practical and seek local diagnosis; do not compost suspected infected plants unless local guidance allows it.",
    },
    "Potato___Early_blight": {
        "symptoms": "Older leaves may show brown lesions with concentric, target-like rings and yellowing around spots.",
        "prevention": "Rotate away from solanaceous crops, manage volunteer potatoes and debris, and avoid plant stress.",
        "treatment": "Confirm the diagnosis and severity locally. Use only locally registered products according to their labels.",
    },
    "Potato___Late_blight": {
        "symptoms": "Water-soaked lesions can enlarge rapidly; pale growth may appear at lesion edges in humid conditions.",
        "prevention": "Use certified seed potatoes, remove cull piles and volunteers, and monitor local late-blight alerts.",
        "treatment": "This can spread rapidly. Contact local extension services promptly for confirmation and current management advice.",
    },
    "Strawberry___Leaf_scorch": {
        "symptoms": "Numerous small purple-to-red spots may develop tan or brown centers, giving leaves a scorched appearance.",
        "prevention": "Use clean planting stock, improve airflow, and remove old infected leaves after harvest as locally advised.",
        "treatment": "Remove affected debris and confirm the cause with local strawberry production guidance.",
    },
    "Tomato___Bacterial_spot": {
        "symptoms": "Small dark, water-soaked leaf spots may develop yellow halos; fruit can have raised, scabby lesions.",
        "prevention": "Use clean seed and transplants, rotate crops, and avoid handling plants when wet.",
        "treatment": "Confirm bacterial disease locally; remove severely affected plants where appropriate and follow regional guidance.",
    },
    "Tomato___Early_blight": {
        "symptoms": "Older leaves often develop brown spots with concentric rings, sometimes with yellowing and lower-leaf drop.",
        "prevention": "Rotate crops, remove infected debris, mulch to reduce soil splash, and water near the soil.",
        "treatment": "Remove affected lower leaves where practical and consult local guidance for registered control options.",
    },
    "Tomato___Late_blight": {
        "symptoms": "Irregular water-soaked lesions can spread quickly; pale growth may appear on leaf undersides in humid weather.",
        "prevention": "Monitor local alerts, use clean transplants, and avoid overhead irrigation where practical.",
        "treatment": "Seek prompt local confirmation and advice because this disease can spread rapidly. Do not rely on an image prediction alone.",
    },
    "Tomato___Leaf_Mold": {
        "symptoms": "Pale or yellow patches may appear on upper leaf surfaces, with olive to gray fuzzy growth beneath in humid conditions.",
        "prevention": "Improve ventilation, reduce leaf wetness, and water at the soil line.",
        "treatment": "Remove badly affected leaves and ask local extension services about suitable management for the growing environment.",
    },
    "Tomato___Septoria_leaf_spot": {
        "symptoms": "Many small circular leaf spots may have pale centers and dark margins, often beginning on lower leaves.",
        "prevention": "Rotate crops, remove infected debris, mulch to limit soil splash, and avoid wetting foliage.",
        "treatment": "Remove affected lower leaves where practical and follow local disease-management guidance.",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "symptoms": "Fine stippling and bronzing may appear on leaves; fine webbing can be visible in heavier infestations.",
        "prevention": "Monitor leaf undersides, reduce dust and plant stress, and conserve beneficial predators.",
        "treatment": "Confirm mites with close inspection. Seek local integrated-pest-management advice before treatment.",
    },
    "Tomato___Target_Spot": {
        "symptoms": "Brown leaf lesions may show concentric rings and can merge, causing yellowing or leaf drop.",
        "prevention": "Improve airflow, rotate crops, and reduce prolonged leaf wetness.",
        "treatment": "Confirm the disease locally and follow region-specific tomato guidance.",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "symptoms": "Leaves may curl upward and yellow, with stunting and reduced fruit set; symptoms can resemble other stresses.",
        "prevention": "Use healthy transplants and monitor whiteflies; follow local vector and virus-management guidance.",
        "treatment": "There is no curative treatment for an infected plant. Confirm locally and ask extension services about vector management and plant removal.",
    },
    "Tomato___Tomato_mosaic_virus": {
        "symptoms": "Leaves may show mottled light and dark green patterns, distortion, or reduced growth.",
        "prevention": "Use clean seed, sanitize tools and hands, and remove infected plant debris as locally advised.",
        "treatment": "There is no curative treatment. Confirm the diagnosis and follow local sanitation recommendations.",
    },
}

GUIDANCE_ALIASES = {
    "Pepper__bell___Bacterial_spot": "Pepper,_bell___Bacterial_spot",
    "Tomato_Bacterial_spot": "Tomato___Bacterial_spot",
    "Tomato_Early_blight": "Tomato___Early_blight",
    "Tomato_Late_blight": "Tomato___Late_blight",
    "Tomato_Leaf_Mold": "Tomato___Leaf_Mold",
    "Tomato_Septoria_leaf_spot": "Tomato___Septoria_leaf_spot",
    "Tomato_Spider_mites_Two_spotted_spider_mite": (
        "Tomato___Spider_mites Two-spotted_spider_mite"
    ),
    "Tomato__Target_Spot": "Tomato___Target_Spot",
    "Tomato__Tomato_YellowLeaf__Curl_Virus": (
        "Tomato___Tomato_Yellow_Leaf_Curl_Virus"
    ),
    "Tomato__Tomato_mosaic_virus": "Tomato___Tomato_mosaic_virus",
}


def get_guidance(class_name: str) -> dict[str, str]:
    if class_name.endswith("healthy"):
        return {
            "symptoms": (
                "The model classified this image as healthy-looking. This does not "
                "rule out early disease, pests, nutrient problems, or other stress."
            ),
            "causes": (
                "No disease cause was identified by this classification. Image analysis "
                "cannot rule out early disease, pests, or environmental stress."
            ),
            "prevention": (
                "Continue regular scouting, maintain balanced irrigation and nutrition, "
                "and use clean tools and planting material."
            ),
            "treatment": (
                "No treatment is suggested from this classification. Recheck if symptoms "
                "appear and consult a local agricultural expert when concerned."
            ),
        }

    guidance = GUIDANCE.get(
        GUIDANCE_ALIASES.get(class_name, class_name),
        {
            "symptoms": (
                "Symptoms vary by crop and growing conditions. Have the affected plant "
                "examined locally to confirm this model classification."
            ),
            "prevention": (
                "Use clean planting material, monitor crops regularly, reduce prolonged "
                "leaf wetness, and remove diseased debris where locally appropriate."
            ),
            "treatment": (
                "Treatment depends on confirmed cause and local conditions. Consult an "
                "agricultural extension specialist; follow product labels and local rules."
            ),
        },
    )
    disease_name = class_name.rsplit("___", maxsplit=1)[-1].lower()
    if "bacterial" in disease_name:
        causes = (
            "This label is commonly associated with bacterial infection, but an image "
            "cannot confirm the organism or rule out look-alike conditions."
        )
    elif any(term in disease_name for term in ("virus", "mosaic", "yellowleaf")):
        causes = (
            "This label may be associated with a plant virus. Confirmation requires "
            "field assessment or diagnostic testing."
        )
    elif "mite" in disease_name:
        causes = (
            "Spider mites may cause this kind of damage. Inspect leaf undersides; "
            "the image alone cannot confirm the pest."
        )
    elif any(
        term in disease_name
        for term in ("rust", "mildew", "blight", "scab", "rot", "spot", "mold", "esca")
    ):
        causes = (
            "This label is often associated with a fungal pathogen, but an image "
            "cannot confirm the organism or rule out look-alike conditions."
        )
    else:
        causes = (
            "The image model cannot establish the exact cause. Pathogens, pests, "
            "weather, and growing conditions can produce similar signs."
        )
    return {**guidance, "causes": causes}
