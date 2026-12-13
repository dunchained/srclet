import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const output = process.argv[2];
const jobs = JSON.parse(await fs.readFile(path.join(output, 'podaci', 'plan_xlsx.json'), 'utf8'));
const log = [];
for (const {file, sheets} of jobs) {
  const book = Workbook.create();
  for (const {name, matrix} of sheets) {
    const sheet = book.worksheets.add(name);
    const last = matrix[0].length;
    const header = matrix[0][0] === 0 ? 1 : 0;
    const rows = sheet.getRangeByIndexes(0, 0, matrix.length, last);
    rows.values = matrix;
    sheet.showGridLines = false;
    rows.format.font = {name:'Arial', size:11};
    rows.format.columnWidth = 16;
    rows.format.rowHeight = 19;
    sheet.getRangeByIndexes(header, 0, 1, last).format = {
      fill:'#204664', font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},
      horizontalAlignment:'center',verticalAlignment:'center'
    };
    if (matrix.length > 25) sheet.freezePanes.freezeRows(header+1);
  }
  book.recalculate();
  const errors = (await book.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',
                    options:{useRegex:true,maxResults:10}})).ndjson;
  log.push({file,errors});
  for (const {name,matrix} of sheets) {
    const range='A1:'+String.fromCharCode(64+matrix[0].length)+Math.min(matrix.length,7);
    const preview=(await book.inspect({kind:'table',range:name+'!'+range,include:'values,formulas',tableMaxRows:7,tableMaxCols:15})).ndjson;
    log.push({file,name,preview});
    const png = await book.render({sheetName:name,range,format:'png',scale:1});
    const pngName = path.basename(file,'.xlsx')+'_'+name+'.png';
    await fs.writeFile(path.join(output,'snimci','ulazi',pngName),new Uint8Array(await png.arrayBuffer()));
  }
  await fs.mkdir(path.dirname(path.join(output,file)),{recursive:true});
  await (await SpreadsheetFile.exportXlsx(book)).save(path.join(output,file));
}
await fs.writeFile(path.join(output,'logovi','ulazi_xlsx.json'), JSON.stringify(log,null,2));
