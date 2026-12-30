# Credits

Furniture models come from Amazon Berkeley Objects (Amazon.com, CC BY 4.0). The full list and what was changed is in `licenses/furniture.md`. Amazon and the brands have nothing to do with this project.

Furniture placement was learned from ProcTHOR-10K by Deitke and others (Apache 2.0), https://github.com/allenai/procthor-10k. Those homes were made by a program with human-written rules, so they teach sensible placement, not taste. DWG, DXF and DWFx files are read with ezpzfile-cad (MIT). The reader for older DWF files is our own, written from the published format description.

Swiss Dwellings by Archilyse AG, licensed CC BY 4.0, https://zenodo.org/records/7788422, gave the European homes. They were turned square to the page, thinned out and redrawn in many styles.

Real layouts for training and for the start screen come from ResPlan by Mohamed Abouagour and Eleftherios Garyfallidis, licensed CC BY 4.0, https://github.com/m-agour/ResPlan. They were converted to metres, filtered, and redrawn as editable walls. If the collection removes a plan, please open an issue and it will be removed here too.

The reader for room photos starts from Google's DeepLabV3+ MobileNetEdgeTPUV2-XS (Apache 2.0) and was trained further on ADE20K (BSD 3-Clause annotations, https://groups.csail.mit.edu/vision/datasets/ADE20K/) and on panoramas labelled by EoMT (MIT, tue-mps/ade20k_semantic_eomt_large_512). Hand drawings were made from the ResPlan and Indian layouts with handwriting fonts under the Open Font License. The room-photo model learned from rooms drawn by this app and from photos in open-hdri-1k (CC0, https://huggingface.co/datasets/leodriesch/open-hdri-1k), which it labelled itself. A sketch from hfrun/floorplan-sketch-to-dxf-samples (CC BY) was used only to test. None of those pictures or fonts are in this folder.

The light, realistic pictures and design rules are physics and hand-written rules, not learned from images or videos.

Built with Claude. MIT licence for the code. Uses three.js (MIT), pdf.js (Apache 2.0) and the Jost font (OFL).
