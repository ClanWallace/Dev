// Export Found Adventure Labs data as a CSV file for processing with a GSAK macro for user statistics.
// ---------------------------------
// (c) copyright 2023 Billy Wallace
// Version 1.6 - 2025-xx-xx

'use strict';

// Cross-browser extension support
window.browser = window.msBrowser || window.browser || window.chrome;

// ----- String Prototype Enhancements -----
String.prototype.trimUnicode = function () {
  return this
    .replace(/^[\s\u00A0\u1680\u180E\u2000-\u200B\u202F\u205F\u3000]+/, '')
    .replace(/[\s\u00A0\u1680\u180E\u2000-\u200B\u202F\u205F\u3000]+$/, '')
    .replace(/&nbsp;/gi, '');
};

String.prototype.latinize = function () {
  return this.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
};

String.prototype.normalizeQuotesAndLatinize = function () {
  return this
    .replace(/[‘’‛‹›]/g, "'")
    .replace(/[“”«»„‟]/g, '"')
    .latinize()
    .replace(/[^\x00-\x7F]/g, '');
};

// ----- Main Function -----
async function processLogs() {
  showPleaseWaitMessage(); // ← Add this here
  document.body.style.cursor = 'wait';

  const take = 50;
  let skip = 0;
  let labs = [];

  const userGuidMatch = /userInfo = { accountId: '([0-9a-fA-F-]+)'/.exec(document.body.innerHTML);
  if (!userGuidMatch) {
    hidePleaseWaitMessage(); // ← In case of early exit
    document.body.style.cursor = 'default';
    alert("Unable to locate user GUID.");
    return;
  }

  const userGuid = userGuidMatch[1];

  // Fetch initial log data
  const initialRes = await fetch("https://labs.geocaching.com/Logs/GetLogsByAdventureGrouping/", {
    method: "POST",
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ id: userGuid, Skip: skip, Take: take })
  });
  const initialLogs = await initialRes.json();
  const totalCount = initialLogs.totalCount;
  let advFind = totalCount;

  const apiCalls = Math.ceil(totalCount / take);

  document.body.style.cursor = 'wait';

  for (let i = 0; i < apiCalls; i++) {
    const response = await fetch("https://labs.geocaching.com/Logs/GetLogsByAdventureGrouping/", {
      method: "POST",
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ id: userGuid, Skip: skip, Take: take })
    });
    const data = await response.json();

    for (const adventure of data.items) {
      const advId = adventure.adventureId;
      const advName = adventure.adventureTitle.trimUnicode().normalizeQuotesAndLatinize().replaceAll(',', '~comma~');
      const advImage = adventure.adventureKeyImageUrl.replace(/.*container\//, '');
      let StageFind = adventure.playerLogs.length;

      const seenLabNames = new Set();
      let labIndex = 1;

      for (const lab of adventure.playerLogs) {
        const foundByMeDate = lab.dateLogged.slice(0, 10);
        const logId = lab.id;
        let labName = lab.stageTitle.trimUnicode().normalizeQuotesAndLatinize().replaceAll(',', '~comma~');
        const labImage = lab.stageKeyImageUrl.replace(/.*container\//, '');
        const labId = lab.stageId;

        if (seenLabNames.has(labName)) {
          labName += ++labIndex;
        } else {
          seenLabNames.add(labName);
        }

        const thisLab = `${advFind},${advId},~quote~${advName}~quote~,${advImage},${StageFind},${labId},~quote~${labName}~quote~,${labImage},${foundByMeDate},${logId}`;
        labs.push(thisLab);
        StageFind--;
      }
      advFind--;
    }
    skip += take;
  }

  await downloadCSV(labs);

  hidePleaseWaitMessage(); // ← Add this here
  document.body.style.cursor = 'default';
}

// ----- CSV Download -----
async function downloadCSV(data = [], file = 'labfinds.csv') {
  const csv = data
    .map((entry, index) => {
      const parts = entry.split(',');
      return {
        original: entry,
        date: parts[8],
        logId: parseInt(parts[9], 10)
      };
    })
    .sort((a, b) => a.date.localeCompare(b.date) || a.logId - b.logId)
    .map((item, i) => `${i + 1},${item.original}`)
    .join('\r\n');

	const blob = new Blob([csv], { type: 'text/plain' });
	const url = URL.createObjectURL(blob);
	const a = document.createElement('a');
	a.href = url;
	a.download = file;
	document.body.appendChild(a);
	a.click();
	document.body.removeChild(a);
	URL.revokeObjectURL(url); // ✅ clean up memory
	alert("Your Adventure Lab Finds CSV file downloaded successfully!");
}

function showPleaseWaitMessage() {
  const waitDiv = document.createElement('div');
  waitDiv.id = 'please-wait-message';
  waitDiv.textContent = '⏳ Please wait...';
  Object.assign(waitDiv.style, {
    position: 'fixed',
    top: '10px',
    left: '50%',
    transform: 'translateX(-50%)',
    backgroundColor: '#333',
    color: '#fff',
    padding: '10px 20px',
    borderRadius: '8px',
    zIndex: '9999',
    fontSize: '16px',
    fontFamily: 'sans-serif',
    boxShadow: '0 0 10px rgba(0,0,0,0.5)'
  });
  document.body.appendChild(waitDiv);
}

function hidePleaseWaitMessage() {
  const waitDiv = document.getElementById('please-wait-message');
  if (waitDiv) waitDiv.remove();
}

// ----- UI: Create Button -----
function createButton() {
  const header = document.querySelector('header');
  if (!header) return;

  let existingBtn = document.getElementById('CWlabs');
  if (existingBtn) existingBtn.remove();

  const btn = document.createElement('button');
  btn.id = 'CWlabs';
  btn.textContent = 'CW Lab Finds';
  btn.style.margin = '0.5em';
  btn.addEventListener('click', processLogs);

  header.appendChild(btn);
}

createButton();