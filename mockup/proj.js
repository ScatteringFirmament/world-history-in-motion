const PROJ=d3=>{const box=[[290,95],[1056,845]],mp=c=>({type:'MultiPoint',coordinates:c});return {
constantinople:d3.geoMercator().fitExtent([[290,136],[1056,856]],mp([[28.873,41.025],[29.024,41.025],[28.95,41.02],[28.95,41.03]])),
borodino:d3.geoConicConformal().parallels([42,58]).rotate([-15,0]).fitExtent(box,mp([[-9.5,39],[39.5,56],[15,38],[15,61.5]])),
kursk:d3.geoConicConformal().parallels([50.4,53]).rotate([-36.3,0]).fitExtent([[290,150],[1036,850]],mp([[33.4,51.6],[39.3,51.6],[36.3,49.95],[36.3,53.15]])),
yellow:d3.geoConicConformal().parallels([48.5,52]).rotate([-4.2,0]).fitExtent(box,mp([[-.6,50],[9.2,50],[4.2,48.05],[4.2,52.75]])),
kurskold:d3.geoConicConformal().parallels([46,60]).rotate([-37,0]).fitExtent(box,mp([[13,52],[62,54],[37,41],[37,62]])),
thermopylae:d3.geoMercator().fitExtent(box,mp([[22.27,38.665],[22.83,38.985]])),
midway:d3.geoMercator().rotate([178,0]).fitExtent(box,mp([[164,28],[-156,28],[-178,18],[-178,41]])),
armada:d3.geoConicConformal().parallels([44,57]).rotate([4,0]).fitExtent(box,mp([[-14,50],[8,50],[-4,41],[-4,60.5]])),
declaration:d3.geoConicConformal().parallels([32,48]).rotate([78,0]).fitExtent(box,mp([[-93,37],[-62,40],[-80,25.5],[-78,49.5]]))}};
if(typeof module!=='undefined')module.exports=PROJ;
