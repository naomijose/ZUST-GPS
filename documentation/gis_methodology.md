ZUST GPS GIS Data Preparation Methodology

1. Introduction
This document explains the process of collecting, organizing, digitizing, and preparing geographical data for the ZUST GPS campus navigation system. The main objective is to transform available campus map references into structured geographical data that can be used to support pedestrian navigation within Zhejiang University of Science and Technology (ZUST), Xiaoheshan Campus. QGIS is used to prepare the geographical layers, while the resulting datasets are exported for integration into the Python application.

2. Data Sources
The geographical data is prepared based on available campus map references. The main references include official campus map materials in PDF and image formats, which provide information about campus buildings, facilities, transportation stops, and the general layout of the campus. These references are used to identify important locations and determine the approximate positions of pedestrian walking paths. The campus map materials serve as the visual foundation for creating the GIS dataset.

3. GIS Software and Coordinate Reference System
QGIS is used as the primary software for geographical data preparation and spatial editing. The project uses the WGS 84 / UTM Zone 51N coordinate reference system (EPSG:32651). This projected coordinate system represents geographical positions using X and Y coordinates measured in meters. It is suitable for measuring distances and calculating the lengths of pedestrian paths. Maintaining a consistent coordinate reference system across the GIS layers is important for ensuring that the geographical features are correctly positioned and that distance calculations are meaningful.

4. Campus Map Digitization
The campus map references are used to identify and represent important geographical features within the campus. The digitization process involves creating separate GIS layers for campus locations and pedestrian walking paths. Point features are used to represent important locations such as buildings, entrances, transportation stops, and intersections. Line features are used to represent pedestrian walking paths connecting different locations. The digitized features are organized into separate layers to make the geographical data easier to manage, edit, and export.

5. Campus Nodes Preparation
The campus nodes layer represents important locations within the campus navigation network. Each location is digitized as a point feature and assigned a unique node identifier. A consistent naming convention is used to distinguish the nodes, such as N01, N02, and N03. The nodes contain relevant information, including their names, types, coordinates, and descriptions where available. The initial destination set includes 23 identified campus locations. Additional junction nodes can be created where necessary to represent intersections and improve the connectivity of the pedestrian network. The node coordinates are stored using the project's projected coordinate reference system.

6. Campus Paths Preparation
The campus paths layer represents the pedestrian walking network connecting the campus nodes. Each walking path is digitized as a line feature based on the available campus map references. The paths are organized so that their endpoints correspond to the appropriate node locations. Each path is assigned a unique path identifier, along with its starting and ending node IDs. Additional attributes are included to describe the path, such as its length, type, direction, and pedestrian accessibility. Path lengths are calculated from the line geometries using the projected coordinate system and stored in meters. Particular attention is given to the connections between paths and nodes because these relationships determine whether the navigation network can support continuous route calculations.

7. Network Connectivity and Data Validation
After creating the node and path layers, the pedestrian network is reviewed to check its structure and connectivity. This process involves checking whether path endpoints correspond to existing nodes and whether connected walking paths meet at the appropriate junctions. The datasets are also reviewed for missing identifiers, invalid geometries, incorrect path lengths, and inconsistent attribute values. The direction and walkability attributes are checked to ensure that the application can distinguish between different types of pedestrian connections. These validation steps help reduce errors when the geographical data is converted into a graph for route calculations.

8. Data Export and Organization
After the GIS layers are prepared, the geographical data is organized and saved in GeoPackage format. The main GIS layers are also exported into CSV files for integration with the Python application. The original GeoPackage is retained to preserve the spatial geometries and attributes of the GIS layers. The QGIS project file is also maintained so that the geographical data can be reviewed and modified when necessary.
The two main exported datasets are:
- campus_nodes.csv
Contains campus location information, including node identifiers, location names, node types, and projected coordinates.
- campus_paths.csv
Contains pedestrian path information, including path identifiers, starting and ending node IDs, path lengths, path attributes, and line geometry when exported in WKT format.

9. Integration with the ZUST GPS Application
The prepared geographical datasets are used as the foundation of the Python-based navigation system. The campus nodes represent the vertices of the navigation graph, while the campus paths represent the edges connecting those vertices. The length of each path is used as an edge weight for calculating walking distances. The resulting graph can support shortest-path algorithms, such as Dijkstra's algorithm, to identify suitable walking routes between selected campus locations. The geographical data can also be used by the application interface to display campus locations, selected destinations, walking routes, and distance information.

10. Conclusion
The GIS data preparation process converts available campus map references into structured geographical datasets for the ZUST GPS navigation system. Through map digitization, coordinate management, pedestrian path preparation, network connectivity checks, and data export, the project establishes the geographical foundation needed for campus navigation. The resulting datasets are designed to support further development of the Python application and provide the information required for graph-based route planning.



Project: ZUST GPS  
Institution: Zhejiang University of Science and Technology  
Campus: Xiaoheshan Campus  
GIS Software: QGIS  
Coordinate Reference System: EPSG:32651