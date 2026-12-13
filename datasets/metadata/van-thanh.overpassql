[out:xml][timeout:45];
(
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$"](10.7885,106.7080,10.8033,106.7250);
  relation["type"="restriction"](10.7885,106.7080,10.8033,106.7250);
  node["highway"="bus_stop"](10.7885,106.7080,10.8033,106.7250);
  node["railway"~"^(station|halt|subway_entrance)$"](10.7885,106.7080,10.8033,106.7250);
  way["railway"~"^(station|halt)$"](10.7885,106.7080,10.8033,106.7250);
);
(._;>>;);
out body;
