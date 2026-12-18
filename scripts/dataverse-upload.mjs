/**
 * 用 Harvard Dataverse REST API 建档 + 上传数据集（绕过浏览器）
 *
 * 用法:
 *   node scripts/dataverse-upload.mjs --token <API_TOKEN> [--publish]
 */

import fs from 'node:fs';
import path from 'node:path';

const BASE = 'https://dataverse.harvard.edu';

const args = process.argv.slice(2);
const token = args.includes('--token') ? args[args.indexOf('--token') + 1] : '';
const publish = args.includes('--publish');
const alias = args.includes('--alias') ? args[args.indexOf('--alias') + 1] : 'reewii';
const zipPath =
  args.includes('--zip')
    ? args[args.indexOf('--zip') + 1]
    : path.resolve('reewii-open-data-v2.2.0.zip');

if (!token) {
  console.error('缺少 --token');
  process.exit(1);
}

async function api(method, urlPath, body, contentType) {
  const res = await fetch(BASE + urlPath, {
    method,
    headers: {
      'X-Dataverse-key': token,
      ...(contentType ? { 'Content-Type': contentType } : {}),
    },
    body,
  });
  const text = await res.text();
  let json = null;
  try {
    json = JSON.parse(text);
  } catch {
    /* not json */
  }
  if (!res.ok) {
    const msg = json ? JSON.stringify(json).slice(0, 600) : text.slice(0, 600);
    const err = new Error(`${method} ${urlPath} -> HTTP ${res.status} ${msg}`);
    err.status = res.status;
    throw err;
  }
  return json;
}

console.log('== 1. 校验 token');
const me = await api('GET', '/api/users/:me');
console.log(`   身份: ${me.data.displayName} <${me.data.email}>  superuser=${me.data.superuser}`);

console.log('== 2. 检查 dataverse 是否已存在');
let targetAlias = alias;
let dvExists = false;
try {
  const dv = await api('GET', `/api/dataverses/${alias}`);
  dvExists = true;
  console.log(`   已存在: ${dv.data.alias} (${dv.data.name})`);
} catch (e) {
  if (e.status === 404) {
    console.log(`   ${alias} 不存在，将创建`);
  } else {
    console.log(`   查询异常: ${e.message}`);
  }
}

if (!dvExists) {
  const dvBody = {
    name: 'ReeWii Open Data',
    alias,
    affiliate: 'ReeWii',
    description:
      'US furniture dimension and clearance datasets: 24 tables, 275 rows, inches. Closed size plus the clearance each piece needs in use. CC BY 4.0.',
    dataverseType: 'ORGANIZATIONS_INSTITUTIONS',
    dataverseContacts: [{ contactEmail: 'reewiin@gmail.com' }],
  };
  try {
    const created = await api('POST', '/api/dataverses/:root', JSON.stringify(dvBody), 'application/json');
    console.log(`   创建成功: ${created.data.alias}`);
  } catch (e) {
    console.log(`   建 dataverse 失败: ${e.message}`);
    console.log('   回退：直接向 root 提交 dataset');
    targetAlias = ':root';
  }
}

console.log('== 3. 创建 dataset 草稿');
const keywords = ['furniture', 'dimensions', 'clearance', 'interior design', 'home', 'sofa', 'rug', 'mattress', 'room planning'];
const desc =
  '24 CSV tables (275 rows) of US furniture dimensions and the clearance each piece needs in use, in inches. ' +
  'Most furniture specs describe the closed dimension only: a 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. ' +
  'These tables carry both the closed size and the in-use size, plus required clearance for circulation, opening and access. ' +
  'Every row records source type (ADA code, regulation, published standard, industry standard, editorial constant), the source wording, a public source URL, and the date last verified. ' +
  'Scope: US residential interiors, inches only.';

const datasetBody = {
  datasetVersion: {
    license: { name: 'CC BY 4.0', uri: 'http://creativecommons.org/licenses/by/4.0' },
    metadataBlocks: {
      citation: {
        fields: [
          {
            typeName: 'title',
            multiple: false,
            typeClass: 'primitive',
            value: 'ReeWii Open Data: US furniture dimension and clearance datasets, v2.2.0',
          },
          {
            typeName: 'author',
            multiple: true,
            typeClass: 'compound',
            value: [
              {
                authorName: { typeName: 'authorName', multiple: false, typeClass: 'primitive', value: 'ReeWii Open Data' },
                authorAffiliation: { typeName: 'authorAffiliation', multiple: false, typeClass: 'primitive', value: 'ReeWii' },
              },
            ],
          },
          {
            typeName: 'datasetContact',
            multiple: true,
            typeClass: 'compound',
            value: [
              {
                datasetContactName: { typeName: 'datasetContactName', multiple: false, typeClass: 'primitive', value: 'ReeWii Open Data' },
                datasetContactEmail: { typeName: 'datasetContactEmail', multiple: false, typeClass: 'primitive', value: 'reewiin@gmail.com' },
              },
            ],
          },
          {
            typeName: 'dsDescription',
            multiple: true,
            typeClass: 'compound',
            value: [
              { dsDescriptionValue: { typeName: 'dsDescriptionValue', multiple: false, typeClass: 'primitive', value: desc } },
            ],
          },
          { typeName: 'subject', multiple: true, typeClass: 'controlledVocabulary', value: ['Engineering', 'Other'] },
          {
            typeName: 'keyword',
            multiple: true,
            typeClass: 'compound',
            value: keywords.map((k) => ({
              keywordValue: { typeName: 'keywordValue', multiple: false, typeClass: 'primitive', value: k },
              keywordVocabulary: { typeName: 'keywordVocabulary', multiple: false, typeClass: 'primitive', value: '' },
              keywordVocabularyURI: { typeName: 'keywordVocabularyURI', multiple: false, typeClass: 'primitive', value: '' },
            })),
          },
          { typeName: 'depositor', multiple: false, typeClass: 'primitive', value: 'ReeWii Open Data' },
          { typeName: 'dateOfDeposit', multiple: false, typeClass: 'primitive', value: new Date().toISOString().slice(0, 10) },
          {
            typeName: 'notesText',
            multiple: false,
            typeClass: 'primitive',
            value:
              'Dataset hub: https://reewii.com/pages/open-data | Website: https://reewii.com | Source: https://github.com/REEWII-hub/reewii-open-data | Mirrors: Zenodo DOI 10.5281/zenodo.25290889, Hugging Face, Kaggle.',
          },
        ],
      },
    },
  },
};

const created = await api('POST', `/api/dataverses/${targetAlias}/datasets`, JSON.stringify(datasetBody), 'application/json');
const datasetId = created.data.id;
const persistentUrl = created.data.persistentUrl;
console.log(`   dataset: id=${datasetId} ${persistentUrl}`);

console.log('== 4. 上传文件');
if (!fs.existsSync(zipPath)) throw new Error('找不到 zip: ' + zipPath);
const buf = fs.readFileSync(zipPath);
const form = new FormData();
form.append('file', new Blob([buf], { type: 'application/zip' }), path.basename(zipPath));
const up = await api('POST', `/api/datasets/${datasetId}/add`, form);
console.log(`   上传完成: ${JSON.stringify(up.data.files?.[0]?.dataFile?.filename || 'ok')}`);

console.log('== 5. 校验结果');
const final = await api('GET', `/api/datasets/${datasetId}`);
const lv = final.data.latestVersion;
const titleField = lv.metadataBlocks.citation.fields.find((f) => f.typeName === 'title');
console.log(`   标题: ${titleField.value}`);
console.log(`   文件数: ${lv.files.length}`);
for (const f of lv.files) console.log(`     - ${f.dataFile.filename} (${f.dataFile.filesize} B)`);
console.log(`   状态: ${lv.versionState || 'Draft'}`);
console.log(`   页面: ${persistentUrl}`);

if (publish) {
  console.log('== 6. 发布');
  const pub = await api('POST', `/api/datasets/${datasetId}/actions/:publish?type=major`);
  console.log(`   已发布: ${pub.data.persistentUrl}  DOI: ${pub.data.persistentUrl.split('/').pop()}`);
} else {
  console.log('');
  console.log('当前是草稿。确认无误后加 --publish 重跑，或在页面上点 Publish。');
  console.log(`草稿编辑页: ${BASE}/dataset.xhtml?persistentId=${persistentUrl}`);
}

console.log('');
console.log('发布后三件事：');
console.log('  1. Organization.sameAs 加这条 dataset 链接');
console.log('  2. open-data 页 Where it has been shared 区块加这条');
console.log('  3. 外链台账记录（渠道 / 日期 / 目标URL / 是否 dofollow）');
