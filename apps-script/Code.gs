// RSVP receiver for yasminandmartin.com.
// Lives in the Google Sheet that collects replies (Extensions > Apps Script).
// Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone".
const SHEET_NAME = 'RSVPs';

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const data = JSON.parse(e.postData.contents);
    let guest = String(data.guest || '').trim().slice(0, 120);
    const reply = data.reply === 'yes' ? 'Accepts' : data.reply === 'no' ? 'Declines' : '';
    if (!guest || !reply) return json({ ok: false });
    if (/^[=+\-@]/.test(guest)) guest = "'" + guest; // never let a name run as a formula
    const book = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = book.getSheetByName(SHEET_NAME) || book.insertSheet(SHEET_NAME);
    if (sheet.getLastRow() === 0) sheet.appendRow(['Received', 'Guest', 'Reply']);
    sheet.appendRow([new Date(), guest, reply]);
    return json({ ok: true });
  } catch (err) {
    return json({ ok: false });
  } finally {
    lock.releaseLock();
  }
}

function json(body) {
  return ContentService.createTextOutput(JSON.stringify(body)).setMimeType(ContentService.MimeType.JSON);
}
