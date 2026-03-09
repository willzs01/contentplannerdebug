import json

with open('C:/Users/willi/.gemini/antigravity/brain/2d6f031e-5f00-44a8-920f-7f912904695b/prod_env.json', 'r', encoding='utf-16') as f:
    data = json.load(f)

print(data.keys())
workflow = data['data']
nodes = workflow['nodes']
connections = workflow['connections']

for node in nodes:
    if node['name'] == 'List Dropbox Files1':
        node['parameters']['url'] = "={{ $pageCount === 0 ? 'https://api.dropboxapi.com/2/files/list_folder' : 'https://api.dropboxapi.com/2/files/list_folder/continue' }}"
        node['parameters']['specifyBody'] = 'json'
        # Safely construct the JSON string so n8n evaluates it cleanly
        node['parameters']['jsonBody'] = "={{ $pageCount === 0 ? { path: '/' + $('clean up incoming dropbox url').first().json['dropbox url'], recursive: true } : { cursor: $response.body.cursor } }}"
        
        # Add pagination options
        if 'options' not in node['parameters']:
            node['parameters']['options'] = {}
        node['parameters']['options']['pagination'] = {
            "pagination": {
                "paginationMode": "updateBody",
                "parameters": {
                    "parameters": []
                },
                "paginationCompleteWhen": "other",
                "completeExpression": "={{ $response.body.has_more === false }}"
            }
        }

for node in nodes:
    if node['name'] == 'Detect Carousels':
        node['parameters']['jsCode'] = """
const originalData = $('List Dropbox Files1').first().json;
const originalEntries = originalData.entries || [];

let hasCarousels = false;
for (const entry of originalEntries) {
  const nameLow = (entry.name || '').toLowerCase();
  const pathLow = (entry.path_display || entry.path_lower || '').toLowerCase();
  if (nameLow.includes('carousel') || pathLow.includes('carousel')) {
    hasCarousels = true;
    break;
  }
}

return { json: { entries: originalEntries, has_carousels: hasCarousels } };
"""

for node in nodes:
    if node['name'] == 'Carousel Scheduler logic':
        node['parameters']['jsCode'] = """// --- CONFIGURATION ---
const warmUpConfig = [
  { posts: 0 }, { posts: 0 }, { posts: 0 }, 
  { posts: 1, type: 'feed' }, { posts: 0 }, { posts: 1, type: 'feed' }, { posts: 0 }, 
  { posts: 1, type: 'feed' }, { posts: 0 }, { posts: 1, type: 'feed' }, 
  { posts: 1, type: 'reel' }, { posts: 1, type: 'reel' }, 
  { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }
];
const regularDailyPosts = 3;

// --- AUDIO ---
let audioList = [];
try {
  const musicNode = $('format music library').first();
  let rawText = '';
  if (musicNode.json.content && musicNode.json.content.parts) {
    rawText = musicNode.json.content.parts[0].text;
  } else if (musicNode.json.output) {
    rawText = musicNode.json.output;
  } else if (musicNode.json.text) {
    rawText = musicNode.json.text;
  } else {
    rawText = JSON.stringify(musicNode.json);
  }
  const match = rawText.match(/\\[[\\s\\S]*\\]/);
  if (match) {
    audioList = JSON.parse(match[0]);
  }
} catch (e) {
  audioList = ['Trending Audio'];
}

let audioIdx = 0;
function getNextSong() {
  if (!audioList || audioList.length === 0) return 'N/A';
  const song = audioList[audioIdx % audioList.length];
  audioIdx++;
  if (typeof song === 'string') return song;
  if (typeof song === 'object' && song !== null) return song.title || Object.values(song).join(' - ');
  return String(song);
}

// --- FILE POOLS ---
const allFiles = $input.all();
const feedPool = [];
const reelPool = [];
const carousels = {};

for (const item of allFiles) {
  const fd = item.json.entries || item.json;
  const pathLow = (fd.path_display || fd.path_lower || '').toLowerCase();
  const nameLow = (fd.name || '').toLowerCase();
  const tag = fd['.tag'] || '';

  if (pathLow.includes('carousel')) {
      const parts = (fd.path_display || '').split('/');
      const carouselIndex = parts.findIndex(p => p.toLowerCase().includes('carousel'));
      const folderPath = carouselIndex >= 0 ? parts.slice(0, carouselIndex + 1).join('/') : parts.slice(0, -1).join('/');
      
      if (!carousels[folderPath]) carousels[folderPath] = { items: [], folderData: null };
      if (tag === 'folder') {
        carousels[folderPath].folderData = fd;
      } else if (nameLow.match(/\\.(jpg|jpeg|png|webp|heic)$/)) {
        carousels[folderPath].items.push(fd);
      }
  } else {
      if (tag === 'folder') continue; 
      
      if (nameLow.match(/\\.(mp4|mov|m4v|webm)$/)) {
        reelPool.push(fd);
      } else if (nameLow.match(/\\.(jpg|jpeg|png|webp|heic)$/)) {
        feedPool.push(fd);
      }
  }
}

// Add carousels to feedPool
for (const path in carousels) {
  const c = carousels[path];
  if (c.items.length > 0) {
    c.items.sort((a, b) => (a.name || '').localeCompare(b.name || ''));
    const folderData = c.folderData || { name: path.split('/').pop(), path_display: path, id: c.items[0].id };
    feedPool.push({
      name: folderData.name,
      path_display: folderData.path_display,
      id: folderData.id,
      content_type: 'carousel',
      preview_image_id: c.items[0].id,
      '.tag': 'carousel'
    });
  }
}

// --- SCHEDULING ---
const out = [];
let day = 1;

function calcTime(slot, total) {
  if (total === 1) return '12:00 PM';
  if (total === 2) return slot === 0 ? '10:00 AM' : '6:00 PM';
  return slot === 0 ? '9:00 AM' : (slot === 1 ? '1:00 PM' : '5:00 PM');
}

function mkPost(fd, d, t, typ) {
  return { json: {
    name: fd.name,
    path_display: fd.path_display,
    id: fd.id,
    preview_image_id: fd.preview_image_id || null,
    fileName: fd.name,
    plan_day: d,
    plan_time: t,
    content_type: typ,
    suggested_audio: getNextSong()
  }};
}

for (const dc of warmUpConfig) {
  if (dc.posts === 0) {
    out.push({ json: { plan_day: day, plan_time: 'N/A', fileName: 'Rest Day', id: 'REST', suggested_audio: 'N/A' }});
  } else {
    for (let i = 0; i < dc.posts; i++) {
      let fd = dc.type === 'feed' ? feedPool.shift() : reelPool.shift();
      if (!fd) fd = dc.type === 'feed' ? reelPool.shift() : feedPool.shift();
      if (fd) {
        let typ = fd.content_type === 'carousel' ? 'carousel' : dc.type;
        out.push(mkPost(fd, day, calcTime(i, dc.posts), typ));
      } else {
        out.push({ json: { plan_day: day, plan_time: 'N/A', fileName: 'No content', id: 'EMPTY', suggested_audio: 'N/A' }});
      }
    }
  }
  day++;
}

while (feedPool.length > 0 || reelPool.length > 0) {
  for (let i = 0; i < regularDailyPosts; i++) {
    let fd = (i === 0 || i === 2) ? (reelPool.shift() || feedPool.shift()) : (feedPool.shift() || reelPool.shift());
    if (fd) {
      let typ = fd.content_type === 'carousel' ? 'carousel' : (fd.name && fd.name.match(/\\.(mp4|mov|m4v|webm)$/i) ? 'reel' : 'feed');
      out.push(mkPost(fd, day, calcTime(i, regularDailyPosts), typ));
    }
  }
  day++;
  if (day > 365) break;
}

return out;
"""

for node in nodes:
    if node['name'] == 'Scheduler logic':
        node['parameters']['jsCode'] = """// --- CONFIGURATION ---
const warmUpConfig = [
  { posts: 0 }, { posts: 0 }, { posts: 0 }, 
  { posts: 1, type: 'feed' }, { posts: 0 }, { posts: 1, type: 'feed' }, { posts: 0 }, 
  { posts: 1, type: 'feed' }, { posts: 0 }, { posts: 1, type: 'feed' }, 
  { posts: 1, type: 'reel' }, { posts: 1, type: 'reel' }, 
  { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }, { posts: 2, type: 'reel' }
];
const regularDailyPosts = 3;

// --- AUDIO ---
let audioList = [];
try {
  const musicNode = $('format music library').first();
  let rawText = '';
  if (musicNode.json.content && musicNode.json.content.parts) {
    rawText = musicNode.json.content.parts[0].text;
  } else if (musicNode.json.output) {
    rawText = musicNode.json.output;
  } else if (musicNode.json.text) {
    rawText = musicNode.json.text;
  } else {
    rawText = JSON.stringify(musicNode.json);
  }
  const match = rawText.match(/\\[[\\s\\S]*\\]/);
  if (match) {
    audioList = JSON.parse(match[0]);
  }
} catch (e) {
  audioList = ['Trending Audio'];
}

let audioIdx = 0;
function getNextSong() {
  if (!audioList || audioList.length === 0) return 'N/A';
  const song = audioList[audioIdx % audioList.length];
  audioIdx++;
  if (typeof song === 'string') return song;
  if (typeof song === 'object' && song !== null) return song.title || Object.values(song).join(' - ');
  return String(song);
}

// --- FILE POOLS ---
const allFiles = $input.all();
const feedPool = [];
const reelPool = [];

for (const item of allFiles) {
  const fd = item.json.entries || item.json;
  const pathLow = (fd.path_display || fd.path_lower || '').toLowerCase();
  const nameLow = (fd.name || '').toLowerCase();
  const tag = fd['.tag'] || '';

  if (tag === 'folder') continue;

  if (nameLow.match(/\\.(mp4|mov|m4v|webm)$/)) {
    reelPool.push(fd);
  } else if (nameLow.match(/\\.(jpg|jpeg|png|webp|heic)$/)) {
    feedPool.push(fd);
  }
}

// --- SCHEDULING ---
const out = [];
let day = 1;

function calcTime(slot, total) {
  if (total === 1) return '12:00 PM';
  if (total === 2) return slot === 0 ? '10:00 AM' : '6:00 PM';
  return slot === 0 ? '9:00 AM' : (slot === 1 ? '1:00 PM' : '5:00 PM');
}

function mkPost(fd, d, t, typ) {
  return { json: {
    name: fd.name,
    path_display: fd.path_display,
    id: fd.id,
    fileName: fd.name,
    plan_day: d,
    plan_time: t,
    content_type: typ,
    suggested_audio: getNextSong()
  }};
}

for (const dc of warmUpConfig) {
  if (dc.posts === 0) {
    out.push({ json: { plan_day: day, plan_time: 'N/A', fileName: 'Rest Day', id: 'REST', suggested_audio: 'N/A' }});
  } else {
    for (let i = 0; i < dc.posts; i++) {
      let fd = dc.type === 'feed' ? feedPool.shift() : reelPool.shift();
      if (!fd) fd = dc.type === 'feed' ? reelPool.shift() : feedPool.shift();
      if (fd) {
        out.push(mkPost(fd, day, calcTime(i, dc.posts), dc.type));
      } else {
        out.push({ json: { plan_day: day, plan_time: 'N/A', fileName: 'No content', id: 'EMPTY', suggested_audio: 'N/A' }});
      }
    }
  }
  day++;
}

while (feedPool.length > 0 || reelPool.length > 0) {
  for (let i = 0; i < regularDailyPosts; i++) {
    let fd = (i === 0 || i === 2) ? (reelPool.shift() || feedPool.shift()) : (feedPool.shift() || reelPool.shift());
    if (fd) {
      let typ = fd.name.match(/\\.(mp4|mov|m4v|webm)$/i) ? 'reel' : 'feed';
      out.push(mkPost(fd, day, calcTime(i, regularDailyPosts), typ));
    }
  }
  day++;
  if (day > 365) break; 
}

return out;
"""

connections['Scan IG Posts Folder'] = {} 
if 'List Dropbox Files1' in connections:
    connections['List Dropbox Files1'] = {
        "main": [
            [
                {
                    "node": "Detect Carousels",
                    "type": "main",
                    "index": 0
                }
            ]
        ]
    }

connections['Detect Carousels'] = {
    "main": [
        [
            {
                "node": "Check for Carousels",
                "type": "main",
                "index": 0
            }
        ]
    ]
}

with open('C:/Users/willi/OneDrive/Desktop/contentplannerdebug/updated_workflow.json', 'w', encoding='utf-8') as f:
    json.dump({'nodes': nodes, 'connections': connections}, f)

print("Workflow successfully written to updated_workflow.json")
