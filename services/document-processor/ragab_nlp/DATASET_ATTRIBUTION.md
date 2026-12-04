# Dataset attribution and licensing notices

**Status:** notices for dataset-derived material that this repository redistributes. The licences below are **as declared** by the dataset author (the dataset card and the licence files shipped in the dataset repository), retrieved on 2026-12-04. **They have not been independently verified**, and this file is not legal advice. If the declarations change or turn out to be wrong, the affected files must be removed or re-licensed.

## 1. The dataset

| | |
|---|---|
| Name | Company Documents v2: Synthetic Business Documents (`AyoubChLin/Company-document-dataset-v2`) |
| Author (per the card) | Cherguelaine Ayoub |
| Dataset page | https://huggingface.co/datasets/AyoubChLin/Company-document-dataset-v2 |
| Generator source (per the card) | https://github.com/AyoubCherguelaine/Company-document-dataset-v2 |
| Declared licence (card metadata `license`) | `apache-2.0` |
| Card text on licences | "Code and generated documents: Apache-2.0. Source data: Northwind (MIT), AdventureWorks (MIT), Chinook (MIT), Sakila (BSD-2); see `licenses/`." |
| Nature of the documents (per the card) | synthetic, born-digital business documents rendered from four open sample databases; issuing companies are synthetic |
| Retrieved | 2026-12-04 (card `README.md`, 17,846 bytes; repository not gated, not private) |

The dataset card asks users to cite it as follows (verbatim):

```bibtex
@misc{cherguelaine2026companydocumentsv2,
  author = {Cherguelaine, Ayoub},
  title = {Company Documents v2: Synthetic Business Documents},
  year = {2026},
  url = {https://github.com/AyoubCherguelaine/Company-document-dataset-v2}
}
```

## 2. What in this repository comes from the dataset

All paths are relative to `services/document-processor/ragab_nlp/`. Only the items below contain or derive from dataset content; the evaluation scripts merely *fetch* rows at run time and store nothing.

### 2.1 Verbatim copies (6 PDF documents)

Unmodified copies of PDF documents fetched from the dataset through its public API. The dataset row address of each copy was **not recorded**, so the source database of each is not independently identified here.

| File | SHA-256 |
|---|---|
| `evaluation/manual_review/demo_pdfs/demo_A1_invoice.pdf` | `8a9981a38ba85d5d9dfb0bfb44b2bafec51961721e6469ffd2420354a903d302` |
| `evaluation/manual_review/demo_pdfs/demo_A2_invoice.pdf` | `1a76c9bb382165cd794c48635b8491bf9c6b553353e932a04a93008d8b2e8575` |
| `evaluation/manual_review/demo_pdfs/demo_B_purchase_order.pdf` | `d4176f787a17b3fc59afcadbdc64569dfd4c802b29407cd58a2a01cb97c0ccd2` |
| `evaluation/manual_review/demo_pdfs/demo_C1_packing_slip.pdf` | `43bd69299a2a8a7510c33676be512819b179f6625a77ed21000de4c9bf32e112` |
| `evaluation/manual_review/demo_pdfs/demo_C2_packing_slip_wrapped.pdf` | `439724fac63a0f1b69c49adad8f1d0b6ae40cca7c48d9c52db004f4275017a58` |
| `evaluation/manual_review/demo_pdfs/demo_D_safe_refusal.pdf` | `41805a06e1d258d1530486b091aa816e79999c49b1eb463412e152bae3baa9d7` |

### 2.2 Derived works (12 stored Reading results)

Each file is the output of this project's Reading stage (PyMuPDF text blocks, boxes and page data) applied to one dataset PDF. They are **modified/derived forms** of the dataset documents: the PDF was not stored, the text was extracted, and fields were added by the Reading stage. The dataset address and the source database below were read from the dataset's own `source` column on 2026-12-04.

| File (`tests/fixtures/golden_readings/`) | config | split | row offset | source database |
|---|---|---|---|---|
| `test__goods_received_note__0.json` | goods_received_note | test | 0 | adventureworks |
| `test__invoice__0.json` | invoice | test | 0 | adventureworks |
| `test__invoice__1274.json` | invoice | test | 1274 | adventureworks |
| `test__invoice__1459.json` | invoice | test | 1459 | adventureworks |
| `test__packing_slip__0.json` | packing_slip | test | 0 | adventureworks |
| `test__packing_slip__4407.json` | packing_slip | test | 4407 | northwind |
| `test__purchase_order__1361.json` | purchase_order | test | 1361 | northwind |
| `train__credit_note__12.json` | credit_note | train | 12 | adventureworks |
| `train__invoice__17671.json` | invoice | train | 17671 | adventureworks |
| `train__packing_slip__23360.json` | packing_slip | train | 23360 | northwind |
| `train__purchase_order__20914.json` | purchase_order | train | 20914 | northwind |
| `validation__shipping_order__0.json` | shipping_order | validation | 0 | adventureworks |

### 2.3 Annotations that include dataset-provided labels

- `tests/fixtures/golden_readings/golden_expected.json` records, per document above, expected values taken from the dataset's generator labels (the dataset's own gold fields), plus this project's pipeline observations.
- `evaluation/manual_review/demo_pdfs/demo_expected.json` records the expected document type of each demo PDF (project-authored).

### 2.4 Model and manifests trained on or drawn from the dataset

- `understanding/classification/ml/artifacts/primary/` (the TF-IDF vectoriser and logistic-regression weights, `training_report.json`, `decision_policy.json`) was trained on 390 documents of the dataset's `train` split (30 per document class, evenly spaced row offsets). Its vocabulary and weights are derived from those documents' text; `training_report.json` lists the training manifest.
- `evaluation/classifier_research/corpus_manifest.json` lists document identifiers and fold assignments of a corpus drawn from the dataset (no document text).

### 2.5 Modifications (Apache-2.0 section 4(b))

The PDFs in 2.1 are not modified. Every other item above has been changed from the original: text extraction and added structure (2.2), added labels and observations (2.3), statistical training (2.4), selection and identifiers (2.4). These changes were made by the authors of this repository, not by the dataset author, who is not responsible for them.

### 2.6 Related notes

- The dataset is synthetic; names, companies and addresses in these files are fictional, as declared by the dataset card. Do not treat them as real persons or businesses.
- This repository contains no other dataset content, and no customer or real trade documents.
- The repository itself carries no licence file. The notices below apply to the dataset-derived material above; they do not license the rest of the repository.

## 3. Licence notices

The dataset (generated documents and generator) is declared under the **Apache License 2.0**, reproduced in full in section 4. The source databases it was generated from are declared under the licences below, reproduced verbatim from the licence files in the dataset repository (`licenses/` folder, retrieved 2026-12-04). Which source databases contributed to the model's training sample and to the 6 demo PDFs is **not recorded**, so all four notices are carried.

### 3.1 AdventureWorks (MIT)

```text
Microsoft SQL Server Sample Code

Copyright (c) Microsoft Corporation

All rights reserved.

MIT License.

Permission is hereby granted, free of charge, to any person obtaining a copy
 of this software and associated documentation files (the "Software"), to deal
 in the Software without restriction, including without limitation the rights
 to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 copies of the Software, and to permit persons to whom the Software is
 furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
 all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
 THE SOFTWARE.
```

### 3.2 Northwind (MIT)

```text
The MIT License (MIT)

Copyright (c) 2016 JP White

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 3.3 Chinook (MIT)

```text
Chinook Database
--------------------------------------
Copyright (c) 2008-2024 Luis Rocha

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated 
documentation files (the "Software"), to deal in the Software without restriction, including without limitation 
the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and 
to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

### 3.4 Sakila (BSD 2-Clause)

```text
BSD 2-Clause License

Copyright (c) 2021, jOOQ Object Oriented Querying
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## 4. Apache License 2.0 (full text)

Retrieved verbatim from https://www.apache.org/licenses/LICENSE-2.0.txt on 2026-12-04.

```text

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS

   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
```

## 5. How this was checked, and what was not

- Done on 2026-12-04: read the dataset card and the four licence files from the dataset repository; looked up the `source` column of the 12 rows in 2.2; checked that the dataset is public and not gated.
- **Not done:** independent verification that the dataset author may license the documents or the source data as declared; identification of the source database of the 6 PDFs in 2.1 and of every training document in 2.4; any legal review.

