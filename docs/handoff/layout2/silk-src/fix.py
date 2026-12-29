W='silk_edge_clearance';C='silk_over_copper'
def c(x,y,r): return (x,y,r-.05,.1)
F=[
('U5','1a5c0939-b7ba-4500-90e1-78c4168fde88','circle',c(146.35,91.7,.2),W+': dot was on the board edge; moved beside pin 1'),
('D8','a5281db0-1c42-4da6-a54b-a55c32ad83a7','delete',(),W+': body side line on the board edge'),
('D8','29e03c30-a402-4596-b94c-58382910289e','seg',(108.2,96.96,106.77,96.96),W+': cathode bar shortened, kept'),
('C22','8863e132-f2d3-41f8-ba0d-7f12c3d9e9de','delete',(),'silk_overlap with U7 pin 1 triangle; body tick only'),
('NTC1','046d556a-7fce-43bc-afd0-75da888ef3ad','delete',(),'silk_overlap with U6 pin 1 dot; body tick only'),
('U6','9ea4c4e1-d808-4ace-ac85-2cfaeaa97e3a','circle',c(126.46,104.33,.15),C+' on NTC1.2: moved to the corner beside pin 1'),
('FL1','05c1cc28-b668-4226-8ad4-76f7cbaf532d','circle',c(115.8,100.34,.2),C+' on C75.1: moved above pin 1'),
('U8','388a7879-6826-41a7-bb41-89d84a500ff3','circle',c(126.28,103.1,.15),C+' on R35.1: moved beside pin 1'),
('J1','fdc6ab13-42f8-411e-99ba-e6375f4c470f','text',(112.5,106.7,1.2,.2),C+' on F1.1'),
('J1','07745fec-b20e-4359-a133-13e669171369','text',(121.2,106.7,1.1,.2),C+' on C30.2'),
('D2','191f1e80-af8a-4fbc-bca6-4a3736c944da','seg',(162.91,105.45,162.91,103.69),'not a DRC item: cathode bar shortened by 0.26 mm for header label 3V3'),
('D2','592cf54e-7586-4d88-981b-0553393f645f','delete',(),'not a DRC item: body side line removed to make room for header labels 10 and 3V3; cathode bar kept'),
('J6','c815ccbe-1812-4f25-a4bb-819263ea11f3','circle',c(111.47,101.05,.125),'dot overlapped pad FL1.3 (found by script, not a DRC item)'),
('L2','45add699-323e-4b3c-b6ac-bb4e4702fa5a','circle',c(153.2,102.76,.15),'dot was 0.015 mm from U3 pad 2 and looked like a U3 mark; moved to L2 corner beside its pin 1'),
('D3','870d799a-8543-4e53-ac0d-cc65c72fc3c8','poly',(.6,-.03,0),'0.05 mm from pad J2.B6: made smaller'),
('U7','ada7c0d2-38e9-47f8-801a-5f79a509170d','poly',(.7,0,-.05),'0.01 mm from pad C22.2: made smaller'),
]
