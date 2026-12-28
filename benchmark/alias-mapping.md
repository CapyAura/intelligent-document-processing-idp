# Alias mapping cho các field trùng tên

File sinh từ `benchmark/align_ground_truth.py`. Mỗi nhóm (file, field) dưới đây
có từ 2 alias trở lên trong `config/query-config.json`. Quy tắc: lần xuất hiện thứ k
của field đó trong các dòng GT của file ứng với alias thứ k cùng field trong config.
Bảng này để người rà đối chiếu alias với đúng người/bên trong từng nhóm.

Tổng: 31 nhóm (file, field), 10 file, 3 loại tài liệu (lease-agreement, sale-contract, service-contract), 62 slot.

| File | Loại | Field | Lần | Alias | Trang | GT |
|---|---|---|---:|---|---:|---|
| service-agreement-01.pdf | service-contract | company_name | 1 | party_a_company_name | 1 | MINH PHAT TRADING COMPANY LIMITED |
| service-agreement-01.pdf | service-contract | tax_id | 1 | party_a_tax_id | 1 | 0312456789 |
| service-agreement-01.pdf | service-contract | address | 1 | party_a_address | 1 | 128 Nguyen Thi Minh Khai Street, District 3, Ho Chi Minh City |
| service-agreement-01.pdf | service-contract | authorized_representative | 1 | party_a_representative | 1 | Daniel Foster |
| service-agreement-01.pdf | service-contract | company_name | 2 | party_b_company_name | 1 | TIN THANH DIGITAL SOLUTIONS JOINT STOCK COMPANY |
| service-agreement-01.pdf | service-contract | tax_id | 2 | party_b_tax_id | 1 | 0309876543 |
| service-agreement-01.pdf | service-contract | address | 2 | party_b_address | 1 | 45 Le Van Viet Street, Thu Duc City, Ho Chi Minh City |
| service-agreement-01.pdf | service-contract | authorized_representative | 2 | party_b_representative | 1 | Michael Chen |
| service-contract-01.pdf | service-contract | company_name | 1 | party_a_company_name | 1 | BLUE SEA TRAVEL COMPANY LIMITED |
| service-contract-01.pdf | service-contract | tax_id | 1 | party_a_tax_id | 1 | 5740045957 |
| service-contract-01.pdf | service-contract | address | 1 | party_a_address | 1 | 150 Bach Dang, Tan Binh District, Ho Chi Minh City |
| service-contract-01.pdf | service-contract | authorized_representative | 1 | party_a_representative | 1 | Michael Thomas |
| service-contract-01.pdf | service-contract | company_name | 2 | party_b_company_name | 1 | NAM VIET MECHANICAL JOINT STOCK COMPANY |
| service-contract-01.pdf | service-contract | tax_id | 2 | party_b_tax_id | 1 | 4129619842 |
| service-contract-01.pdf | service-contract | address | 2 | party_b_address | 1 | 361 Cach Mang Thang Tam, District 10, Ho Chi Minh City |
| service-contract-01.pdf | service-contract | authorized_representative | 2 | party_b_representative | 1 | Michael Jones |
| service-contract-02.pdf | service-contract | company_name | 1 | party_a_company_name | 1 | DONG DUONG LOGISTICS JOINT STOCK COMPANY |
| service-contract-02.pdf | service-contract | tax_id | 1 | party_a_tax_id | 1 | 5951913884 |
| service-contract-02.pdf | service-contract | address | 1 | party_a_address | 1 | 291 Le Van Viet, District 5, Ho Chi Minh City |
| service-contract-02.pdf | service-contract | authorized_representative | 1 | party_a_representative | 1 | Andrew Johnson |
| service-contract-02.pdf | service-contract | company_name | 2 | party_b_company_name | 1 | DONG DUONG LOGISTICS JOINT STOCK COMPANY |
| service-contract-02.pdf | service-contract | tax_id | 2 | party_b_tax_id | 1 | 1022907331 |
| service-contract-02.pdf | service-contract | address | 2 | party_b_address | 1 | 270 Hai Ba Trung, District 10, Ho Chi Minh City |
| service-contract-02.pdf | service-contract | authorized_representative | 2 | party_b_representative | 1 | Daniel Miller |
| service-contract-03.pdf | service-contract | company_name | 1 | party_a_company_name | 1 | MINH PHAT TRADING COMPANY LIMITED |
| service-contract-03.pdf | service-contract | tax_id | 1 | party_a_tax_id | 1 | 6698086242 |
| service-contract-03.pdf | service-contract | address | 1 | party_a_address | 1 | 11 Nguyen Van Cu, District 1, Ho Chi Minh City |
| service-contract-03.pdf | service-contract | authorized_representative | 1 | party_a_representative | 1 | Rachel Taylor |
| service-contract-03.pdf | service-contract | company_name | 2 | party_b_company_name | 1 | NAM VIET MECHANICAL COMPANY LIMITED |
| service-contract-03.pdf | service-contract | tax_id | 2 | party_b_tax_id | 1 | 1114548346 |
| service-contract-03.pdf | service-contract | address | 2 | party_b_address | 1 | 294 Hai Ba Trung, Thu Duc City, Ho Chi Minh City |
| service-contract-03.pdf | service-contract | authorized_representative | 2 | party_b_representative | 1 | Olivia Thomas |
| lease-agreement-02.pdf | lease-agreement | address | 1 | lessor_address | 1 | 170 Nguyen Van Cu, District 10, Ho Chi Minh City |
| lease-agreement-02.pdf | lease-agreement | address | 2 | lessee_address | 1 | 12 Nguyen Trai, Binh Thanh District, Ho Chi Minh City |
| lease-agreement-03.pdf | lease-agreement | address | 1 | lessor_address | 1 | 6 Hai Ba Trung, Thu Duc City, Ho Chi Minh City |
| lease-agreement-03.pdf | lease-agreement | address | 2 | lessee_address | 1 | 203 Nguyen Van Cu, Thu Duc City, Ho Chi Minh City |
| lease-agreement-04.pdf | lease-agreement | address | 1 | lessor_address | 1 | 7 Nguyen Trai, District 5, Ho Chi Minh City |
| lease-agreement-04.pdf | lease-agreement | address | 2 | lessee_address | 1 | 347 Vo Van Tan, Phu Nhuan District, Ho Chi Minh City |
| sale-contract-01.pdf | sale-contract | company_name | 1 | seller_company_name | 1 | TIN THANH DIGITAL SOLUTIONS COMPANY LIMITED |
| sale-contract-01.pdf | sale-contract | tax_id | 1 | seller_tax_id | 1 | 2773235165 |
| sale-contract-01.pdf | sale-contract | address | 1 | seller_address | 1 | 389 Cach Mang Thang Tam, District 1, Ho Chi Minh City |
| sale-contract-01.pdf | sale-contract | authorized_representative | 1 | seller_representative | 1 | Grace Johnson |
| sale-contract-01.pdf | sale-contract | company_name | 2 | buyer_company_name | 1 | DAI VIET TECHNOLOGY JOINT STOCK COMPANY |
| sale-contract-01.pdf | sale-contract | tax_id | 2 | buyer_tax_id | 1 | 8414713309 |
| sale-contract-01.pdf | sale-contract | address | 2 | buyer_address | 1 | 144 Phan Xich Long, Thu Duc City, Ho Chi Minh City |
| sale-contract-01.pdf | sale-contract | authorized_representative | 2 | buyer_representative | 1 | Michael Williams |
| sale-contract-02.pdf | sale-contract | company_name | 1 | seller_company_name | 1 | NAM VIET MECHANICAL COMPANY LIMITED |
| sale-contract-02.pdf | sale-contract | tax_id | 1 | seller_tax_id | 1 | 1455656171 |
| sale-contract-02.pdf | sale-contract | address | 1 | seller_address | 1 | 333 Ly Thuong Kiet, Phu Nhuan District, Ho Chi Minh City |
| sale-contract-02.pdf | sale-contract | authorized_representative | 1 | seller_representative | 1 | Richard Jones |
| sale-contract-02.pdf | sale-contract | company_name | 2 | buyer_company_name | 1 | MINH PHAT TRADING COMPANY LIMITED |
| sale-contract-02.pdf | sale-contract | tax_id | 2 | buyer_tax_id | 1 | 2197297280 |
| sale-contract-02.pdf | sale-contract | address | 2 | buyer_address | 1 | 389 Le Van Viet, District 3, Ho Chi Minh City |
| sale-contract-02.pdf | sale-contract | authorized_representative | 2 | buyer_representative | 1 | Jessica Miller |
| sale-contract-03.pdf | sale-contract | company_name | 1 | seller_company_name | 1 | NAM VIET MECHANICAL COMPANY LIMITED |
| sale-contract-03.pdf | sale-contract | tax_id | 1 | seller_tax_id | 1 | 3821029856 |
| sale-contract-03.pdf | sale-contract | address | 1 | seller_address | 1 | 151 Cach Mang Thang Tam, District 5, Ho Chi Minh City |
| sale-contract-03.pdf | sale-contract | authorized_representative | 1 | seller_representative | 1 | Laura Brown |
| sale-contract-03.pdf | sale-contract | company_name | 2 | buyer_company_name | 1 | DONG DUONG LOGISTICS COMPANY LIMITED |
| sale-contract-03.pdf | sale-contract | tax_id | 2 | buyer_tax_id | 1 | 8361448142 |
| sale-contract-03.pdf | sale-contract | address | 2 | buyer_address | 1 | 267 Dien Bien Phu, Phu Nhuan District, Ho Chi Minh City |
| sale-contract-03.pdf | sale-contract | authorized_representative | 2 | buyer_representative | 1 | Joseph Brown |

Nhóm trùng có giá trị giống hệt nhau giữa các lần xuất hiện:

- `service-contract-02.pdf` / `company_name`: 2 lần cùng mang `DONG DUONG LOGISTICS JOINT STOCK COMPANY`. Vẫn map theo thứ tự xuất hiện; không thể phân biệt alias nào là lần nào chỉ dựa vào giá trị, nhưng hai alias cùng field nên chấm theo multiset.

## Ngoại lệ không chấm được

| File | Loại | Alias | Field | Lần | Lý do |
|---|---|---|---|---:|---|
| lease-agreement-01.pdf | lease-agreement | lessee_address | address | 2 | GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee nên không có đáp án chuẩn cho lessee_address |
