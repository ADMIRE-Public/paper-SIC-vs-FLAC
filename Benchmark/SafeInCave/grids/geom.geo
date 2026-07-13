// length unit is meter
gridsize = 0.0127; // 0.5 inch 
//gridsize = 0.00254; // 0.1 inch

Ly = 0.1524; // 6 inch radius
//Lz = 0.254; // 10 inch
Lz = 0.0254; // 1 inch height
R = 0.0254; // 1 inch radius

Point(1) = {R, 0.0, 0.0, gridsize/10}; //
Point(2) = {Ly, 0.0 , 0.0, gridsize};
Point(3) = {Ly, 0.0, -Lz, gridsize};
Point(4) = {R, 0.0, -Lz, gridsize/10}; //

Point(5) = {0.0, R, -Lz, gridsize/10}; //
Point(6) = {0.0, R, 0, gridsize/10}; //
Point(7) = {0.0, Ly, 0, gridsize};
Point(8) = {0.0, Ly, -Lz, gridsize};

Point(9) = {0.0, 0.0, 0.0, gridsize};
Point(10) = {0.0, 0.0, -Lz, gridsize};

Line(1) = {2, 1};
Line(2) = {3, 2};
Line(3) = {4, 3};
Line(4) = {1, 4};
Circle(5) = {6, 9, 1};
Line(6) = {6, 5};
Circle(7) = {5, 10, 4};
Line(8) = {5, 8};
Line(9) = {8, 7};
Line(10) = {7, 6};
Circle(11) = {7, 9, 2};
Circle(12) = {8, 10, 3};

// use right-hand rule to decide normal direction and the correct sign
Curve Loop(1) = {1, 4, 3, 2};
Plane Surface(1) = {1};
Curve Loop(2) = {4, -7, -6, 5};
Surface(2) = {-2}; // use Surface for arc surface!!
Curve Loop(3) = {6, 8, 9, 10};
Plane Surface(3) = {-3};
Curve Loop(4) = {2, -11, -9, 12};
Surface(4) = {-4}; // use Surface for arc surface!!
Curve Loop(5) = {5, -1, -11, 10};
Plane Surface(5) = {5};
Curve Loop(6) = {7, 3, -12, -8};
Plane Surface(6) = {-6};

Surface Loop(1) = {1, -2, 3, 5, 4, 6};
Volume(1) = {1};

Physical Surface("BOTTOM", 13) = {6};
Physical Surface("TOP", 14) = {5};
Physical Surface("OUTER", 15) = {4};
Physical Surface("SIDE_X", 16) = {3}; // x = 0, side
Physical Surface("SIDE_Y", 17) = {1}; // y = 0, front
Physical Surface("HOLEWALL", 18) = {2};
Physical Volume("DOMAIN", 19) = {1};

