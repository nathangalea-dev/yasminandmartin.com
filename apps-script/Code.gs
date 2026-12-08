// RSVP receiver for yasminandmartin.com (from the design's "Google Sheet setup" notes).
// Lives in the Google Sheet that collects replies (Extensions > Apps Script).
// Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone".
// One row per guest device: ID, Name, Reply, Last updated. A changed reply updates the row.
function doPost(e) {
  var d = JSON.parse(e.postData.contents);
  var clean = function (v) { v = String(v || '').slice(0, 120); return /^[=+\-@]/.test(v) ? "'" + v : v; };
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sh.getLastRow() === 0) sh.appendRow(['ID', 'Name', 'Reply', 'Last updated']);
  var ids = sh.getRange(1, 1, sh.getLastRow(), 1).getValues();
  var row = -1;
  for (var i = 1; i < ids.length; i++) if (ids[i][0] === d.id) { row = i + 1; break; }
  var vals = [clean(d.id), clean(d.name), clean(d.reply), new Date()];
  if (row > 0) sh.getRange(row, 1, 1, 4).setValues([vals]); else sh.appendRow(vals);
  return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
}
