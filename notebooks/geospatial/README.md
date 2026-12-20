# MapReader and geospatial images 

## Examples of using MapReader with scanned maps or earth observation imagery

### Worked Examples 

These subdirectories contain jupyter notebooks that use MapReader for different tasks.

| Worked Example Name  | Task Type | Input Type | Link to Input Data Source | Brief Description of What Notebook Does | Output Type | Model | Related Paper | Created By |
| ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- |
| classification_one_inch_maps  | Patch Classification| Historical Maps | https://cloud.maptiler.com/tiles/uk-osgb63k1885/ | Classify patches from OS 1-inch maps | MapReader patch output | None (created in notebook) | (no paper)| Kasra Hosseini, Rosie Wood |
| context_classification_one_inch_maps | Patch Classification: Context Model | Historical Maps | https://cloud.maptiler.com/tiles/uk-osgb63k1885/ | Classify patches from OS 1-inch maps using context models | MapReader patch outputs | None (created in notebook) | (no paper) | Rosie Wood |
|text_spotting_one_inch_maps | Text Spotting | Historical Maps | https://cloud.maptiler.com/tiles/uk-osgb63k1885/ | Detect & Recognize text on OS 1-inch maps | MapReader patch outputs | https://github.com/rwood-97/DeepSolo/tree/dev and https://github.com/rwood-97/DPText-DETR | (no paper) | Rosie Wood |
| iiif_download | Text Spotting | Historical Maps (georeferenced IIIF) | https://annotations.allmaps.org/manifests/a0d6d3379cfd9f0a | Download a map georeferenced in Allmaps as a GeoTIFF and detect & recognize text on it | GeoJSON | https://github.com/maps-as-data/MapTextPipeline | (no paper) | Rosie Wood |
| iiif_annotations | Text Spotting | Historical Maps (any IIIF manifest) | https://digital.library.illinois.edu/items/8b2e3ed0-d675-0137-6f52-02d0d7bfd6e4-5 | Detect & recognize text on a map that need not be georeferenced, save it as IIIF web annotations, then georeference it with Allmaps GCPs | IIIF web annotations, GeoJSON | https://github.com/maps-as-data/MapTextPipeline | (no paper) | Kalle Westerling |
<!--| Content Cell  | Content Cell  | Content Cell  | Content Cell  | Content Cell  | Content Cell  |-->


### Worked Example Required Files

These files are located within the worked_examples directory because they are required to run various notebooks provided here.

| Required Files Name  |  File Type | Link to File Example | Brief Description of File | Created By |
| ------------- | ------------- | ------------- | ------------- | ------------- |
| metadata_OS_Six_Inch_GB_WFS_light.json | json | [6-inch OS metadata](https://github.com/Living-with-machines/MapReader/blob/main/worked_examples/geospatial/NLS_metadata/metadata_OS_Six_Inch_GB_WFS_light.json) | Metadata for different historical map collections used in worked examples | National Library of Scotland  | 
| metadata_OS_One_Inch_GB_WFS_light.json  | json | [1-inch OS metadata](https://github.com/Living-with-machines/MapReader/blob/main/worked_examples/geospatial/NLS_metadata/metadata_OS_One_Inch_GB_WFS_light.json) | Metadata for different historical map collections used in worked examples | National Library of Scotland  | 
<!--| Content Cell  | Content Cell  | Content Cell  | Content Cell  | Content Cell  |-->

#### How can I contribute a worked example?

Open a ["Documentation Update"](https://github.com/Living-with-machines/MapReader/issues/new?assignees=&labels=documentation&projects=&template=documentation_update.md&title=) ticket and pitch your contribution to the team!

