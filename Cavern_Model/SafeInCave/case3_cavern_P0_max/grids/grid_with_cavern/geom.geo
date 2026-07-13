// length unit is in meter

gsize_salt = 100;
gsize_cap = gsize_salt/5;
gsize_cavern = gsize_salt/20;

Ly = 914.4; // m, 3000 ft, domain width
Lz1 = 670.56; // m, 2200 ft, top of caprock
Lz2 = 914.4; // m, 3000 ft, top of salt
Lz3 = 3048; // bottom of domain

h = 243.84; // m, 800 ft, distance between TOS to TOC (top of cavern)--------to be changed
H = 243.84; // m, 800 ft, cavern vertical wall height-------------to be changed
R = 30.48; // m, 100 ft, cavern radius-------------to be changed

Point(1) = {0.0, 0.0, -Lz2, gsize_cap};
Point(2) = {Ly, 0.0, -Lz2, gsize_salt};
Point(3) = {Ly, 0.0, -Lz3, gsize_salt};
Point(4) = {0.0, 0.0, -Lz3, gsize_salt};

Point(5) = {0.0, 0.0, -Lz2-h, gsize_cavern}; 
Point(6) = {0.0, 0.0, -Lz2-h-R, gsize_salt};
Point(7) = {0.0, 0.0, -Lz2-h-R-H, gsize_salt};
Point(8) = {0.0, 0.0, -Lz2-h-R-H-R, gsize_cavern};

Point(9) = {R, 0.0, -Lz2-h-R, gsize_cavern};
Point(10) = {R, 0.0, -Lz2-h-R-H, gsize_cavern};

Point(11) = {0, R, -Lz2-h-R-H, gsize_cavern};
Point(12) = {0, R, -Lz2-h-R, gsize_cavern};
Point(13) = {0, Ly, -Lz2, gsize_salt};
Point(14) = {0, Ly, -Lz3, gsize_salt};

Point(15) = {0, 0, -Lz1, gsize_cap};
Point(16) = {Ly, 0, -Lz1, gsize_salt};
Point(17) = {0, Ly, -Lz1, gsize_salt};
Point(18) = {0, 0, 0, gsize_salt};
Point(19) = {Ly, 0, 0, gsize_salt};
Point(20) = {0, Ly, 0, gsize_salt}; 

Line(1) = {8, 4};
Line(2) = {4, 3};
Line(3) = {3, 2};
Line(4) = {2, 1};
Line(5) = {1, 5};
Circle(6) = {5, 6, 9};
Circle(7) = {8, 7, 10};
Line(8) = {9, 10};

Line(9) = {4, 14};
Line(10) = {14, 13};
Line(11) = {13, 1};
Circle(12) = {14, 4, 3};
Circle(13) = {13, 1, 2};
Circle(14) = {8, 7, 11};
Circle(15) = {11, 7, 10};
Circle(16) = {5, 6, 12};
Circle(17) = {12, 6, 9};
Line(18) = {12, 11};

Line(19) = {15, 1};
Line(20) = {2, 16};
Line(21) = {13, 17};
Line(22) = {18, 15};
Line(23) = {16, 19};
Line(24) = {17, 20};

Line(25) = {16, 15};
Circle(26) = {17, 15, 16};
Line(27) = {17, 15};
Line(28) = {19, 18};
Circle(29) = {20, 18, 19};
Line(30) = {20, 18};

Curve Loop(1) = {12, 3, -13, -10};
Surface(1) = {-1};
Curve Loop(2) = {4, -11, 13};
Plane Surface(2) = {-2};
Curve Loop(3) = {5, 6, 8, -7, 1, 2, 3, 4};
Plane Surface(3) = {3};
Curve Loop(4) = {9, 10, 11, 5, 16, 18, -14, 1};
Plane Surface(4) = {-4};
Curve Loop(5) = {9, 12, -2};
Plane Surface(5) = {5};
Curve Loop(6) = {7, -15, -14};
Surface(6) = {6};
Curve Loop(7) = {15, -8, -17, 18};
Surface(7) = {7};
Curve Loop(8) = {17, -6, 16};
Surface(8) = {8};
Curve Loop(9) = {-4, 20, 25, 19};
Surface(9) = {9};
Curve Loop(10) = {13, 20, -26, -21};
Surface(10) = {-10};
Curve Loop(11) = {-11, 21, 27, 19};
Surface(11) = {-11};
Curve Loop(12) = {-25, 23, 28, 22};
Surface(12) = {12};
Curve Loop(13) = {26, 23, -29, -24};
Surface(13) = {-13};
Curve Loop(14) = {-27, 24, 30, 22};
Surface(14) = {-14};
Curve Loop(15) = {25, -27, 26};
Surface(15) = {-15};
Curve Loop(16) = {28, -30, 29};
Surface(16) = {-16};

Surface Loop(1) = {3, 4, 6, 7, 8, 2, 1, 5};
Volume(1) = {1};
Surface Loop(2) = {9, 11, 15, 10, 2};
Volume(2) = {2};
Surface Loop(3) = {12, 14, 16, 13, 15};
Volume(3) = {3};

Physical Surface("BOTTOM", 31) = {5};
Physical Surface("TOP", 32) = {16};
Physical Surface("OUTER", 33) = {1, 10, 13};
Physical Surface("SIDE_X", 34) = {4, 11, 14}; // x = 0, side
Physical Surface("SIDE_Y", 35) = {3, 9, 12}; // y = 0, front
Physical Surface("CAVWALL", 36) = {6, 7, 8};
Physical Volume("SALT", 37) = {1};
Physical Volume("CAPROCK", 38) = {2};
Physical Volume("OVERBURDEN", 39) = {3};
