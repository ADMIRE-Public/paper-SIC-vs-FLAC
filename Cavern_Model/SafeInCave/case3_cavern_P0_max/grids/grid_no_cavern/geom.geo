// length unit is in meter
//gsize_salt = 10;
//gsize_cap = gsize_salt/5;
//gsize_cavern = gsize_salt/20;

//Ly = 76.2;
//Lz1 = 55.88;
//Lz2 = 76.2;
//Lz3 = 254;

//h = 20.32;
//H = 20.32;
//R = 2.54;

gsize_salt = 100;
gsize_cap = gsize_salt/2;
gsize_cavern = gsize_salt/20;

Ly = 914.4;
Lz1 = 670.56;
Lz2 = 914.4;
Lz3 = 3048;

h = 243.84;
H = 243.84;
R = 30.48;

Point(1) = {0.0, 0.0, 0.0, gsize_salt};
Point(2) = {Ly, 0.0, 0.0, gsize_salt};
Point(3) = {0.0, Ly, 0.0, gsize_salt};

Point(4) = {0.0, 0.0, -Lz1, gsize_cap};
Point(5) = {Ly, 0.0, -Lz1, gsize_cap};
Point(6) = {0.0, Ly, -Lz1, gsize_cap};

Point(7) = {0.0, 0.0, -Lz2, gsize_cap};
Point(8) = {Ly, 0.0, -Lz2, gsize_cap};
Point(9) = {0.0, Ly, -Lz2, gsize_cap};

Point(10) = {0.0, 0.0, -Lz3, gsize_salt};
Point(11) = {Ly, 0.0, -Lz3, gsize_salt};
Point(12) = {0.0, Ly, -Lz3, gsize_salt};

Line(1) = {11, 10};
Line(2) = {10, 12};
Line(3) = {10, 7};
Line(4) = {7, 4};
Line(5) = {4, 1};
Line(6) = {1, 2};
Line(7) = {2, 5};
Line(8) = {5, 4};
Line(9) = {4, 6};
Line(10) = {6, 3};
Line(11) = {3, 1};
Line(12) = {7, 9};
Line(13) = {9, 6};
Line(14) = {9, 12};
Line(15) = {11, 8};
Line(16) = {8, 5};
Line(17) = {8, 7};
Circle(18) = {12, 10, 11};
Circle(19) = {8, 7, 9};
Circle(20) = {6, 4, 5};
Circle(21) = {2, 1, 3};

Curve Loop(1) = {6, 21, 11};
Plane Surface(1) = {1};
Curve Loop(2) = {8, 9, 20};
Plane Surface(2) = {2};
Curve Loop(3) = {17, 12, -19};
Plane Surface(3) = {3};
Curve Loop(4) = {18, 1, 2};
Plane Surface(4) = {4};
Curve Loop(5) = {1, 3, -17, -15};
Plane Surface(5) = {-5};
Curve Loop(6) = {17, 4, -8, -16};
Plane Surface(6) = {-6};
Curve Loop(7) = {8, 5, 6, 7};
Plane Surface(7) = {-7};
Curve Loop(8) = {5, -11, -10, -9};
Plane Surface(8) = {8};
Curve Loop(9) = {4, 9, -13, -12};
Plane Surface(9) = {9};
Curve Loop(10) = {12, 14, -2, 3};
Plane Surface(10) = {10};
Curve Loop(11) = {18, 15, 19, 14};
Surface(11) = {-11};
Curve Loop(12) = {19, 13, 20, -16};
Surface(12) = {12};
Curve Loop(13) = {20, -7, 21, -10};
Surface(13) = {-13};
Surface Loop(1) = {4, 11, 5, 10, 3};
Volume(1) = {1};
Surface Loop(2) = {3, 6, 9, 12, 2};
Volume(2) = {2};
Surface Loop(3) = {2, 7, 8, 1, 13};
Volume(3) = {3};

Physical Surface("BOTTOM", 22) = {4};
Physical Surface("TOP", 23) = {1};
Physical Surface("SIDE_X", 24) = {10, 9, 8};
Physical Surface("SIDE_Y", 25) = {5, 6, 7};
Physical Surface("OUTER", 26) = {13, 12, 11};
Physical Volume("SALT", 27) = {1};
Physical Volume("CAPROCK", 28) = {2};
Physical Volume("OVERBURDEN", 29) = {3};
