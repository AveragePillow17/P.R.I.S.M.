import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const out = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(await fs.readFile(path.join(out, 'bom_v003_data.json'), 'utf8'));
const wb = Workbook.create();
const pcb = wb.worksheets.add('PCB BOM');
const portable = wb.worksheets.add('Portable assembly');
const navy = '#17324D', teal = '#146B70', amber = '#FFF1CE', gray = '#E7EBEF';

function base(sheet, end, lastCol) {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastCol}${end}`).format.font = {name:'Arial', size:10, color:'#182533'};
  sheet.getRange(`A1:${lastCol}${end}`).format.verticalAlignment = 'center';
  sheet.getRange(`A1:${lastCol}${end}`).format.wrapText = true;
  sheet.getRange(`A1:${lastCol}${end}`).format.rowHeight = 54;
  sheet.getRange(`A1:${lastCol}1`).format.rowHeight = 12;
  sheet.getRange(`A2:${lastCol}2`).format.rowHeight = 28;
  sheet.getRange(`A3:${lastCol}4`).format.rowHeight = 24;
  sheet.getRange(`A5:${lastCol}5`).format.rowHeight = 12;
  sheet.getRange(`A6:${lastCol}6`).format.rowHeight = 36;
  sheet.getRange('A2').format.font = {name:'Arial',size:16,bold:true,color:navy};
  sheet.getRange('A2:H4').format.wrapText = false;
  for (const row of [2,3,4]) sheet.getRange(`A${row}:H${row}`).merge();
  sheet.freezePanes.freezeRows(6);
  sheet.freezePanes.freezeColumns(1);
  sheet.tabColor = teal;
}
function header(sheet,range) {
  sheet.getRange(range).format.fill=navy;
  sheet.getRange(range).format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};
}
function width(sheet,col,chars) {sheet.getRange(`${col}:${col}`).format.columnWidth=chars;}
function quoteFormat(sheet,start,end,qtyCol,unitCol,totalCol) {
  sheet.getRange(`${unitCol}${start}:${unitCol}${end}`).format.fill=amber;
  sheet.getRange(`${unitCol}${start}:${totalCol}${end}`).setNumberFormat('"$"#,##0.0000;[Red]("$"#,##0.0000);"$"0.0000');
  sheet.getRange(`${totalCol}${start}`).formulas=[[`=IF(AND(${qtyCol}${start}>0,ISNUMBER(${unitCol}${start})),${qtyCol}${start}*${unitCol}${start},"")`]];
  sheet.getRange(`${totalCol}${start}:${totalCol}${end}`).fillDown();
  sheet.dataValidations.add({range:`${unitCol}${start}:${unitCol}${end}`,rule:{type:'decimal',operator:'greaterThanOrEqual',formula1:0}});
}

const pcbEnd = data.purchase.length+6;
base(pcb,pcbEnd,'M');
pcb.getRange('A2').values=[['PRISM / Revision 003 bill of materials']];
pcb.getRange('A3').values=[['ENGINEERING REVIEW — routing, electrical validation and supplier qualification remain open.']];
pcb.getRange('A4').values=[[`${data.metadata.placements} PCB sites | ${data.metadata.fitted_quantity} fitted | ${data.metadata.dnp_quantity} DNP | ${data.metadata.pcb_feature_quantity} PCB features | ${data.metadata.unresolved_groups} groups lack a selected MPN`]];
pcb.getRange('J2').values=[['Quote inputs']];
pcb.getRange('J2').format.font={name:'Arial',size:12,bold:true,color:teal};
pcb.getRange('J3:M4').merge();
pcb.getRange('J3').values=[['Amber cells accept supplier unit quotes in USD, excluding tax, shipping, assembly fees and wastage. Line amounts remain blank until quoted. Quantities are for one PCB; no spare allowance. DNP and board features have zero purchase quantity. Specified MPNs are engineering selections, not verified stock or production approval.']];
pcb.getRange('A6:H6').values=[['References','Buy qty','Value / function','Selected MPN','Assembly','Part selection','Unit quote (USD)','Line quote (USD)']];
pcb.getRange('J6:M6').values=[['KiCad footprint','Engineering status','Schematic source / datasheet','Engineering notes']];
pcb.getRange(`A7:H${pcbEnd}`).values=data.purchase.map(p=>[
  p.References,p.PurchaseQuantity,p.Value,p.SelectedMPN || (p.Assembly==='PCB FEATURE'?'PCB feature':'UNRESOLVED'),
  p.Assembly,p.PartSelection,null,null]);
pcb.getRange(`J7:M${pcbEnd}`).values=data.purchase.map(p=>[
  p.Footprint,p.EngineeringStatus,p.Datasheet||'No datasheet link in source schematic',p.Notes||'Verify footprint, ratings and ordering suffix before purchase.']);
pcb.tables.add(`A6:H${pcbEnd}`,true,'PcbBomTable').showFilterButton=true;
header(pcb,'A6:H6');header(pcb,'J6:M6');
for(const [col,w] of Object.entries({A:29,B:9,C:23,D:34,E:14,F:22,G:17,H:17,I:3,J:57,K:30,L:65,M:95}))width(pcb,col,w);
pcb.getRange(`B7:B${pcbEnd}`).setNumberFormat('0');
pcb.getRange(`B7:B${pcbEnd}`).format.horizontalAlignment='center';
quoteFormat(pcb,7,pcbEnd,'B','G','H');
pcb.getRange(`F7:F${pcbEnd}`).conditionalFormats.add('containsText',{text:'UNRESOLVED',format:{fill:'#FBE0D6',font:{bold:true,color:'#9D3419'}}});
pcb.getRange(`E7:E${pcbEnd}`).conditionalFormats.add('containsText',{text:'DNP',format:{fill:gray,font:{color:'#59646E'}}});
pcb.getRange(`E7:E${pcbEnd}`).conditionalFormats.add('containsText',{text:'PCB FEATURE',format:{fill:gray,font:{color:'#59646E'}}});
for(let i=0;i<data.purchase.length;i++){
  const p=data.purchase[i],row=i+7;
  const lines=Math.max(Math.ceil(p.References.length/27),Math.ceil(p.Value.length/23),Math.ceil(p.SelectedMPN.length/31),Math.ceil(p.Notes.length/88),Math.ceil(p.Datasheet.length/60),Math.ceil(p.EngineeringStatus.length/28));
  pcb.getRange(`A${row}:M${row}`).format.rowHeight=Math.max(54,lines*14+12);
  if(p.PurchaseQuantity===0) pcb.getRange(`G${row}:H${row}`).format.fill=gray;
}

const portableEnd=data.portable_assembly.length+6;
base(portable,portableEnd,'J');
portable.getRange('A2').values=[['PRISM / Portable assembly bill of materials']];
portable.getRange('A3').values=[['One complete unit — custom harnesses, pack procurement and fit verification remain open.']];
portable.getRange('A4').values=[['The pack quantity is one assembled 1S4P pack, containing four matched cells. Cells are not purchased twice.']];
portable.getRange('I2:J4').merge();
portable.getRange('I2').values=[['Print the fit coupon first. Confirm the actual display and completed pack envelope before final enclosure printing. Standard hardware dimensions are specifications; supplier order codes remain to be selected. No prices or stock are assumed.']];
portable.getRange('A6:G6').values=[['Item','Qty','Selected part / specification','Selection status','Unit quote (USD)','Line quote (USD)','Assembly notes']];
portable.getRange('I6').values=[['Manufacturer source / procurement reference']];
portable.getRange(`A7:G${portableEnd}`).values=data.portable_assembly.map(p=>[
  p.Item,p.Quantity,p.SelectedPartOrSpecification,p.SelectionStatus,null,null,p.Notes]);
portable.getRange(`I7:I${portableEnd}`).values=data.portable_assembly.map(p=>[p.Source||'Project assembly specification; exact supplier SKU pending where stated.']);
portable.tables.add(`A6:G${portableEnd}`,true,'PortableBomTable').showFilterButton=true;
header(portable,'A6:G6');header(portable,'I6:J6');
for(const [col,w] of Object.entries({A:30,B:8,C:49,D:24,E:17,F:17,G:80,H:3,I:80,J:3}))width(portable,col,w);
portable.getRange(`A7:J${portableEnd}`).format.rowHeight=80;
portable.getRange(`B7:B${portableEnd}`).setNumberFormat('0');
portable.getRange(`B7:B${portableEnd}`).format.horizontalAlignment='center';
quoteFormat(portable,7,portableEnd,'B','E','F');
portable.getRange(`D7:D${portableEnd}`).conditionalFormats.add('containsText',{text:'PENDING',format:{fill:amber,font:{color:'#704B00'}}});

// Exercise the quote calculations with nonzero and zero values, then restore blanks.
pcb.getRange('G7').values=[[0.25]];
portable.getRange('E7').values=[[0]];
if(pcb.getRange('H7').values[0][0] !== data.purchase[0].PurchaseQuantity*0.25) throw new Error('PCB quote multiplication failed');
if(portable.getRange('F7').values[0][0] !== 0) throw new Error('Zero-value quote was not preserved');
pcb.getRange('G7').clear({applyTo:'contents'});
portable.getRange('E7').clear({applyTo:'contents'});
wb.recalculate();
if(pcb.getRange('H7').values[0][0] !== '' || portable.getRange('F7').values[0][0] !== '') throw new Error('Unquoted line amount must be blank');
const verification={metadata:data.metadata,
  sheets:await wb.inspect({kind:'sheet',include:'id,name',maxChars:1200}),
  pcb:await wb.inspect({kind:'region',sheetId:'PCB BOM',range:'A6:H12',include:'values,formulas',maxChars:4000,tableMaxRows:7,tableMaxCols:8}),
  assembly:await wb.inspect({kind:'region',sheetId:'Portable assembly',range:'A6:G10',include:'values,formulas',maxChars:3500,tableMaxRows:5,tableMaxCols:7}),
  errors:await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:2500}),
  quote_tests:'Nonzero multiplication, zero quote and restored blank quote passed; quote cells delivered blank.'};
await fs.writeFile(path.join(out,'bom_v003_workbook_verification.json'),JSON.stringify(verification,null,2));
for(const [sheetName,range,name] of [['PCB BOM','A1:H18','pcb_bom_preview.png'],['Portable assembly','A1:G13','portable_bom_preview.png'],['Portable assembly',`A19:G${portableEnd}`,'portable_hardware_preview.png']]){
  const preview=await wb.render({sheetName,range,scale:1.3,format:'png'});
  await fs.writeFile(path.join(out,name),new Uint8Array(await preview.arrayBuffer()));
}
const xlsx=await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(path.join(out,'PRISM_BOM_v003.xlsx'));
console.log(JSON.stringify({file:'PRISM_BOM_v003.xlsx',...data.metadata,quote_tests:verification.quote_tests,formula_errors:verification.errors},null,2));
