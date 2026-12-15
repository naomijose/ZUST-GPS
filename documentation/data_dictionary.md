ZUST GPS Data Dictionary

1. Introduction
This document describes the geographical datasets used in the ZUST GPS campus navigation system. The datasets represent the pedestrian navigation network of Zhejiang University of Science and Technology (ZUST), Xiaoheshan Campus. They contain information about important campus locations, geographical coordinates, and walking paths connecting different locations. The data is prepared using QGIS and exported into CSV format for use in the Python application. The geographical data consists of two main components: campus nodes and campus paths.

2. Dataset Overview
The project uses the following main data files:
- campus_nodes.csv
Contains information about important locations within the campus, including buildings, entrances, transportation stops, and intersections. Each location is represented by a unique node ID and its geographical coordinates.
- campus_paths.csv
Contains information about pedestrian walking paths connecting different campus nodes. Each path has a starting node, an ending node, a calculated length, and other attributes describing the path.
- campus_data.gpkg
The GeoPackage file stores the original GIS layers, including their spatial geometries and associated attributes. It serves as the main geographical data source for further editing and reference.

3. Coordinate Reference System
The geographical datasets use the WGS 84 / UTM Zone 51N coordinate reference system (EPSG:32651). This projected coordinate system represents geographical positions using X and Y coordinates measured in meters. Using this coordinate reference system makes it possible to calculate distances between geographical features and measure pedestrian path lengths in meters. The coordinate values in the datasets are projected coordinates rather than latitude and longitude.

4. Campus Nodes
Campus nodes represent important geographical locations within the ZUST Xiaoheshan Campus. They serve as reference points in the pedestrian navigation network. Each node is assigned a unique identifier to make it easy to locate and connect with other nodes. Nodes may represent campus buildings, building entrances, bus stops, metro stations, intersections, and other important locations. Additional junction nodes may also be created to represent points where multiple walking paths meet.
The campus nodes dataset contains the following main attributes:
- node_id: A unique identifier assigned to each geographical point, such as N001, N002, and N003.
- name_zw: The name of the location represented by the node (in Chinese).
- name_en: The name of the location represented by the node (in English).
- node_type: The category of the location, such as building, entrance, junction, bus stop, or metro station.
- x: The X coordinate (Easting) of the node, measured in meters.
- y: The Y coordinate (Northing) of the node, measured in meters.
The actual exported dataset may contain additional attributes depending on the final GIS layer configuration. Each node must have a unique ID. This ID is used to identify locations and establish connections with pedestrian paths. Consistent node identification is important because the Python application uses these identifiers to determine how different locations are connected within the navigation network.

5. Campus Paths
Campus paths represent pedestrian walking routes connecting different campus nodes. Each path is stored as a line feature in the GIS dataset. Its geometry represents the shape and position of the walking path on the campus map. The path information is used to construct the edges of the navigation graph in the Python application.
The campus paths dataset contains the following main attributes:
- edge_id: A unique identifier assigned to each pedestrian path, such as P001, P002, and P003.
- from_node: The ID of the node where the path begins.
- to_node: The ID of the node where the path ends.
- distance_m: The length of the pedestrian path in meters, calculated from its line geometry.
- direction: Indicates whether the path supports travel in both directions or only one direction.
- walkable: Indicates whether the path is available for pedestrian travel.
- geometry: The spatial representation of the path, stored as Well-Known Text (WKT) when exported using the AS_WKT geometry option.

The final exported CSV may contain additional attributes depending on the GIS layer configuration. Every path must connect two existing nodes through its starting and ending node identifiers. For example, a path connecting N001 and N002 represents a pedestrian connection between those two locations. These relationships allow the application to identify possible movements between campus locations and construct a graph for route calculations. For bidirectional paths, pedestrians can travel in both directions. For one-way paths, the direction attribute must be considered when constructing the navigation graph.

6. Relationship Between Nodes and Paths
The campus navigation network follows a graph-based structure. Nodes represent geographical locations, while paths represent the connections between those locations. Each path has a corresponding length that can be used as the edge weight in a graph. The node and path datasets work together to describe the pedestrian network. The Python application uses this information to construct a graph and calculate possible walking routes between selected starting points and destinations.

7. Data Validation
To maintain the accuracy and reliability of the navigation network, the geographical datasets should be checked before being integrated into the application.
The validation process includes checking that:
- Every node has a unique identifier.
- Every path has a unique identifier.
- All starting and ending node IDs correspond to existing nodes.
- Node coordinates are complete and use the correct coordinate reference system.
- Path lengths are valid and measured in meters.
- Path geometries are valid and represent the intended walking routes.
- Connected paths meet at the appropriate nodes.
- Non-walkable paths are excluded from pedestrian route calculations.
These checks help prevent errors when constructing the navigation graph and calculating routes.

8. Application Usage
The geographical datasets provide the spatial foundation of the ZUST GPS application. They are used to display campus locations, identify starting points and destinations, construct the pedestrian navigation graph, calculate walking distances, and support shortest-path algorithms. The datasets also provide the geographical information needed to display selected walking routes on the campus map.

9. Conclusion
The campus nodes and campus paths datasets form the main geographical components of the ZUST GPS navigation system. By organizing campus locations and pedestrian connections into structured datasets, the project provides the geographical information required for graph construction and campus route planning.



Project: ZUST GPS  
Institution: Zhejiang University of Science and Technology  
Campus: Xiaoheshan Campus  