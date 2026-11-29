// Boîtier de l'Œil à détection quantique — v0.1 (16/11/2026), OpenSCAD (gratuit)
// Carte : Seeed XIAO ESP32-S3 Sense, LED 5 mm, diffuseur = disque acrylique 30 x 2 mm (film blanc laissé des deux côtés).
//
// Trois pièces, à imprimer en NOIR (PLA ou PETG), 3 périmètres au moins, remplissage 20 % ou plus :
//   1. socle  : loge la carte, toit percé au-dessus de l'objectif, tube bas qui porte le diffuseur
//   2. chapeau: tube haut qui pince le diffuseur, LED plantée dans le toit, pattes dehors
//   3. fond   : plaque qui ferme le socle par en dessous
// Chemin de la lumière : LED -> chambre haute -> diffuseur -> chambre basse -> objectif. Aucun autre passage.
//
// !!! COTES À MESURER AU PIED À COULISSE AVANT D'IMPRIMER (valeurs par défaut = estimations) !!!
//   carte_l, carte_w, pile_h, obj_x, obj_y, obj_d, usb_z0, usb_h
//
// Choisir la pièce à exporter en STL :
piece = "tout";   // "socle", "chapeau", "fond" ou "tout" (vue d'ensemble éclatée)

/* ---------- Paramètres ---------- */
$fn   = 96;
jeu   = 0.3;     // jeu d'emboîtement (augmenter à 0.4 si ça force)
paroi = 2.4;     // épaisseur des parois (>= 2 mm pour être opaque)

// Carte XIAO ESP32-S3 Sense (pile XIAO + carte caméra), objectif vers le haut
carte_l = 21.0;  // longueur (axe X, côté USB-C à X négatif)          À MESURER
carte_w = 17.8;  // largeur (axe Y)                                    À MESURER
pile_h  = 15.0;  // hauteur totale de la pile, objectif compris        À MESURER
obj_x   = 0.0;   // décalage du centre de l'objectif / centre carte (X) À MESURER
obj_y   = 0.0;   // décalage du centre de l'objectif / centre carte (Y) À MESURER
obj_d   = 9.0;   // diamètre du trou au-dessus de l'objectif (fût + 1 mm)
usb_w   = 10.0;  // largeur du passage USB-C
usb_z0  = 0.5;   // bas du passage USB-C, depuis le DESSOUS de la carte À MESURER
usb_h   = 5.0;   // hauteur du passage USB-C                           À MESURER
fil_d   = 3.0;   // trou de sortie des deux fils LED (D1 et GND), à boucher à la colle chaude

// Optique
diff_d  = 30.0;  // diamètre du diffuseur
diff_e  = 2.0;   // épaisseur du diffuseur (film compris : mesurer, souvent ~2.1)
tube_di = 26.0;  // diamètre intérieur des tubes (< diff_d : le diffuseur repose sur le bord)
h_bas   = 10.0;  // objectif -> diffuseur
h_haut  = 15.0;  // diffuseur -> LED
led_d   = 5.1;   // trou de LED (LED 5 mm ; collerette 5.8 mm retenue dessus)
toit    = 2.0;   // épaisseur des toits
jupe    = 4.0;   // hauteur de la jupe du chapeau qui coiffe le tube bas (chicane anti-lumière)

/* ---------- Dérivés ---------- */
cav_l  = carte_l + 2*jeu + 1.0;
cav_w  = carte_w + 2*jeu + 1.0;
cav_h  = 3.0 + pile_h + 0.5;   // la carte repose sur la lèvre du fond (3 mm)
logement_d = diff_d + 2*jeu;                 // logement du diffuseur
tube_de = logement_d + 2*paroi;              // diamètre extérieur des tubes
socle_l = max(cav_l + 2*paroi, tube_de + 2*paroi + 2*jeu);
socle_w = max(cav_w + 2*paroi, tube_de + 2*paroi + 2*jeu);
socle_h = cav_h + toit;
fond_e  = 2.0;   // épaisseur du fond
levre   = 3.0;   // hauteur de la lèvre du fond qui rentre dans le socle

/* ---------- Pièces ---------- */
module socle() {
  difference() {
    union() {
      // boîte
      translate([-socle_l/2, -socle_w/2, 0]) cube([socle_l, socle_w, socle_h]);
      // tube bas, posé sur le toit, centré sur l'objectif
      translate([obj_x, obj_y, socle_h]) cylinder(d = tube_de, h = h_bas + diff_e);
    }
    // cavité de la carte, ouverte par en dessous
    translate([-cav_l/2, -cav_w/2, -0.01]) cube([cav_l, cav_w, cav_h + 0.01]);
    // trou au-dessus de l'objectif
    translate([obj_x, obj_y, cav_h - 0.1]) cylinder(d = obj_d, h = toit + 0.2);
    // chambre basse
    translate([obj_x, obj_y, socle_h - 0.01]) cylinder(d = tube_di, h = h_bas + diff_e + 0.02);
    // logement du diffuseur (lamage en haut du tube)
    translate([obj_x, obj_y, socle_h + h_bas]) cylinder(d = logement_d, h = diff_e + 0.01);
    // passage USB-C (paroi X négative)
    translate([-socle_l/2 - 0.1, -usb_w/2, levre + usb_z0]) cube([(socle_l - cav_l)/2 + 0.2, usb_w, usb_h]);
    // sortie des fils LED (paroi Y positive, en haut)
    translate([0, socle_w/2 - (socle_w - cav_w)/2 - 0.1, cav_h - fil_d/2 - 1])
      rotate([-90, 0, 0]) cylinder(d = fil_d, h = (socle_w - cav_w)/2 + 0.2);
  }
}

module chapeau() {
  // dessiné à l'endroit : z = 0 au niveau du dessus du diffuseur
  difference() {
    union() {
      cylinder(d = tube_de, h = h_haut + toit);                                  // tube haut
      translate([0, 0, -jupe]) cylinder(d = tube_de + 2*jeu + 2*paroi, h = jupe); // jupe
    }
    translate([0, 0, -0.01]) cylinder(d = tube_di, h = h_haut + 0.01);          // chambre haute
    translate([0, 0, -jupe - 0.01]) cylinder(d = tube_de + 2*jeu, h = jupe + 0.02); // coiffe le tube bas
    translate([0, 0, h_haut - 0.1]) cylinder(d = led_d, h = toit + 0.2);        // LED
  }
}

module fond() {
  translate([-socle_l/2, -socle_w/2, 0]) cube([socle_l, socle_w, fond_e]);
  // lèvre qui rentre dans la cavité
  difference() {
    translate([-(cav_l - 2*jeu)/2, -(cav_w - 2*jeu)/2, fond_e]) cube([cav_l - 2*jeu, cav_w - 2*jeu, levre]);
    translate([-(cav_l - 2*jeu)/2 + 1.6, -(cav_w - 2*jeu)/2 + 1.6, fond_e])
      cube([cav_l - 2*jeu - 3.2, cav_w - 2*jeu - 3.2, levre + 0.1]);
  }
}

/* ---------- Sortie ---------- */
if (piece == "socle")   socle();
if (piece == "chapeau") translate([0, 0, h_haut + toit]) rotate([180, 0, 0]) chapeau();   // toit sur le plateau
if (piece == "fond")    fond();
if (piece == "tout") {
  socle();
  translate([obj_x, obj_y, socle_h + h_bas + diff_e + 12]) chapeau();
  %translate([obj_x, obj_y, socle_h + h_bas + 6]) cylinder(d = diff_d, h = diff_e); // diffuseur (fantôme)
  translate([0, 0, -12 - fond_e]) fond();
}
