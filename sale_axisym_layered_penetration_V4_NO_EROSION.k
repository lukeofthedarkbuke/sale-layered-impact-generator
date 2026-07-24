$# LS-DYNA Keyword file created by LS-PrePost(R) 2025 R1 (v4.12.0) - 01Oct2024
$# Created on Jul-25-2026 (01:19:38)
*KEYWORD
*TITLE
$#                                                                         title
S-ALE AXISYMMETRIC IMPEDANCE-GRADED IMPACT
*CONTROL_ENERGY
$#    hgen      rwen    slnten     rylen     irgen     maten     drlen     disen
         2         2         2         2         2         1         1         1
$
$ Units: mm - ms - g - N - MPa
$ X = radial coordinate; Y = impact/axis coordinate.
$ Generic concept case; non-eroding baseline for robust first execution.
$
*CONTROL_TERMINATION
$#  endtim    endcyc     dtmin    endeng    endmas     nosol
      0.04         0       0.0       0.0       0.0         0
*CONTROL_TIMESTEP
$#  dtinit    tssfac      isdo    tslimt     dt2ms      lctm     erode     ms1st
       0.0      0.67         0       0.0       0.0         0         0         0
*DATABASE_GLSTAT
$#      dt    binary      lcur     ioopt
2.50000E-4         0         0         1
*DATABASE_MATSUM
$#      dt    binary      lcur     ioopt
2.50000E-4         0         0         1
*DATABASE_BINARY_D3PLOT
$#      dt      lcdt      beam     npltc    psetid
2.50000E-4         0         0         0         0
$
$ Axis face: no-flow/symmetry. Remaining outer faces: non-reflecting.
*BOUNDARY_SALE_MESH_FACE
$#  bctype     mshid      negx      posx      negy      posy      negz      posz
NOFLOW             1         1         0         0         0         0         0
NONREFL            1         0         1         1         1         0         0
$
$ Background air.
*MAT_NULL
$#     mid        ro        pc        mu     terod     cerod        ym        pr
         11.22500E-6-1.0000E-6       0.0       0.0       0.0       0.0       0.0
$
$ Generic high-strength steel penetrator.
*MAT_JOHNSON_COOK
$ MID,RO,G,E,PR,DTF,VP,RATEOP
$#     mid        ro         g         e        pr       dtf        vp    rateop
         2   0.00785   79300.0       0.0       0.0       0.0       0.0       0.0
$ A,B,N,C,M,TM,TR,EPS0
$#       a         b         n         c         m        tm        tr      epso
    1000.0     600.0      0.26     0.014      1.03    1793.0     293.0     0.001
$ CP,PC,SPALL,IT,D1,D2,D3,D4
$ D1=100 suppresses uncalibrated JC failure in this concept model.
$#      cp        pc     spall        it        d1        d2        d3        d4
     477.0-1.0000E20       0.0       0.0     100.0       0.0       0.0       0.0
$ D5,EROD,EFMIN,NUMINT
$ EROD=1 disables element erosion; penetration is S-ALE advection.
$#      d5c2/p/xnp/d      erod     efmin    numint         k      eps1
       0.0       1.01.00000E-6       0.0       0.0       0.0       0.0
$
$ Generic aluminum-like front layer.
*MAT_JOHNSON_COOK
$ MID,RO,G,E,PR,DTF,VP,RATEOP
$#     mid        ro         g         e        pr       dtf        vp    rateop
         3    0.0027   26000.0       0.0       0.0       0.0       0.0       0.0
$ A,B,N,C,M,TM,TR,EPS0
$#       a         b         n         c         m        tm        tr      epso
     350.0     400.0      0.34     0.015       1.0     925.0     293.0     0.001
$ CP,PC,SPALL,IT,D1,D2,D3,D4
$ D1=100 suppresses uncalibrated JC failure in this concept model.
$#      cp        pc     spall        it        d1        d2        d3        d4
     900.0-1.0000E20       0.0       0.0     100.0       0.0       0.0       0.0
$ D5,EROD,EFMIN,NUMINT
$ EROD=1 disables element erosion; penetration is S-ALE advection.
$#      d5c2/p/xnp/d      erod     efmin    numint         k      eps1
       0.0       1.01.00000E-6       0.0       0.0       0.0       0.0
$
$ Generic copper-like momentum-spreading interlayer.
*MAT_JOHNSON_COOK
$ MID,RO,G,E,PR,DTF,VP,RATEOP
$#     mid        ro         g         e        pr       dtf        vp    rateop
         4   0.00893   45000.0       0.0       0.0       0.0       0.0       0.0
$ A,B,N,C,M,TM,TR,EPS0
$#       a         b         n         c         m        tm        tr      epso
      90.0     292.0      0.31     0.025      1.09    1356.0     293.0     0.001
$ CP,PC,SPALL,IT,D1,D2,D3,D4
$ D1=100 suppresses uncalibrated JC failure in this concept model.
$#      cp        pc     spall        it        d1        d2        d3        d4
     385.0-1.0000E20       0.0       0.0     100.0       0.0       0.0       0.0
$ D5,EROD,EFMIN,NUMINT
$ EROD=1 disables element erosion; penetration is S-ALE advection.
$#      d5c2/p/xnp/d      erod     efmin    numint         k      eps1
       0.0       1.01.00000E-6       0.0       0.0       0.0       0.0
$
$ Generic medium-strength steel backing.
*MAT_JOHNSON_COOK
$ MID,RO,G,E,PR,DTF,VP,RATEOP
$#     mid        ro         g         e        pr       dtf        vp    rateop
         5   0.00785   79300.0       0.0       0.0       0.0       0.0       0.0
$ A,B,N,C,M,TM,TR,EPS0
$#       a         b         n         c         m        tm        tr      epso
     600.0     500.0      0.26     0.014      1.03    1793.0     293.0     0.001
$ CP,PC,SPALL,IT,D1,D2,D3,D4
$ D1=100 suppresses uncalibrated JC failure in this concept model.
$#      cp        pc     spall        it        d1        d2        d3        d4
     477.0-1.0000E20       0.0       0.0     100.0       0.0       0.0       0.0
$ D5,EROD,EFMIN,NUMINT
$ EROD=1 disables element erosion; penetration is S-ALE advection.
$#      d5c2/p/xnp/d      erod     efmin    numint         k      eps1
       0.0       1.01.00000E-6       0.0       0.0       0.0       0.0
$
$ Vacuum AMMG. This is not initially filled; it is retained as
$ an ALE failure-switch fallback required by R14 when erosion exists.
*MAT_VACUUM
$#     mid       rho
         61.0000E-12
$
$ Two nodes are sufficient: S-ALE generates its own mesh.
$ NID=1 is the mesh origin/reference node.
$ NID=2 is the projectile ellipsoid center.
*NODE
$#   nid               x               y               z      tc      rc
       1             0.0             0.0             0.0       0       0
       2             0.0           -11.5             0.0       0       0
$
$ Target geometry is parameterized through boxes.
*DEFINE_BOX
$#   boxid       xmn       xmx       ymn       ymx       zmn       zmx
       101       0.0      10.0       0.0       4.0      -1.0       1.0
*DEFINE_BOX
$#   boxid       xmn       xmx       ymn       ymx       zmn       zmx
       102       0.0      10.0       4.0       8.0      -1.0       1.0
*DEFINE_BOX
$#   boxid       xmn       xmx       ymn       ymx       zmn       zmx
       103       0.0      10.0       8.0      18.0      -1.0       1.0
$
$ Initial velocity for the projectile material.
*DEFINE_VECTOR
$#     vid        xt        yt        zt        xh        yh        zh       cid
       201       0.0    1200.0       0.0       0.0       0.0       0.0         0
$
$ Structured axisymmetric mesh: fine impact corridor plus outer padding.
*ALE_STRUCTURED_MESH
$ MSHID,DPID,NBID,EBID,TDEATH
$#   mshid      dpid      nbid      ebid    unused    unused    unused    tdeath
         1       900   1000000   1000000                              1.00000E16
$ CPIDX,CPIDY,CPIDZ,NID0,LCSID
$#   cpidx     cpidy     cpidz      nid0     lcsid
      1001      1002         0         1         0
*ALE_STRUCTURED_MESH_CONTROL_POINTS
$#    cpid    unused     icase       sfo    unused      offo
      1001                   1       0.0                 0.0
$#                 n                   x            ratio/xl
                   1                 0.0                 0.0
$ segment 0 -> 12: 48 elements, actual dx=0.25
                  49                12.0                 0.0
$ segment 12 -> 15: 6 elements, actual dx=0.5
                  55                15.0                 0.0
*ALE_STRUCTURED_MESH_CONTROL_POINTS
$#    cpid    unused     icase       sfo    unused      offo
      1002                   1       0.0                 0.0
$#                 n                   x            ratio/xl
                   1               -24.0                 0.0
$ segment -24 -> -18: 12 elements, actual dx=0.5
                  13               -18.0                 0.0
$ segment -18 -> 18: 144 elements, actual dx=0.25
                 157                18.0                 0.0
$ segment 18 -> 40: 44 elements, actual dx=0.5
                 201                40.0                 0.0
$
$ Volume filling is executed in order: background, layers, projectile.
*ALE_STRUCTURED_MESH_VOLUME_FILLING
$    mshid              ammgto             nsample                           vid
$#   mshid    unused    ammgto    unused   nsample    unused   unused-       vid
         1          AIR                          3                             0
$     geom    in/out        e1        e2        e3        e4        e5
$#    geom    in/out        e1        e2        e3        e4        e5
ALL                0       0.0       0.0       0.0       0.0       0.0
*ALE_STRUCTURED_MESH_VOLUME_FILLING
$    mshid              ammgto             nsample                           vid
$#   mshid    unused    ammgto    unused   nsample    unused   unused-       vid
         1          AL_FRONT                     3                             0
$     geom    in/out        e1        e2        e3        e4        e5
$#    geom    in/out     boxid        e2        e3        e4        e5
BOXCOR             0       101       0.0       0.0       0.0       0.0
*ALE_STRUCTURED_MESH_VOLUME_FILLING
$    mshid              ammgto             nsample                           vid
$#   mshid    unused    ammgto    unused   nsample    unused   unused-       vid
         1          CU_LAYER                     3                             0
$     geom    in/out        e1        e2        e3        e4        e5
$#    geom    in/out     boxid        e2        e3        e4        e5
BOXCOR             0       102       0.0       0.0       0.0       0.0
*ALE_STRUCTURED_MESH_VOLUME_FILLING
$    mshid              ammgto             nsample                           vid
$#   mshid    unused    ammgto    unused   nsample    unused   unused-       vid
         1          ST_BACK                      3                             0
$     geom    in/out        e1        e2        e3        e4        e5
$#    geom    in/out     boxid        e2        e3        e4        e5
BOXCOR             0       103       0.0       0.0       0.0       0.0
*ALE_STRUCTURED_MESH_VOLUME_FILLING
$    mshid              ammgto             nsample                           vid
$#   mshid    unused    ammgto    unused   nsample    unused   unused-       vid
         1          PROJ                         5                           201
$     geom    in/out      node        rx        ry        rz     lcsid
$#    geom    in/out       nid    radiix    radiiy    radiiz     lcsid
ELLIPSOID          0         2       3.0       8.5       3.0         0
*EOS_LINEAR_POLYNOMIAL
$ EOSID,C0,C1,C2,C3,C4,C5,C6
$#   eosid        c0        c1        c2        c3        c4        c5        c6
         1       0.0     0.142       0.0       0.0       0.0       0.0       0.0
$ E0,V0
$#      e0        v0
       0.0       1.0
*EOS_GRUNEISEN
$ EOSID,C,S1,S2,S3,GAMMA0,A,E0
$#   eosid         c        s1        s2        s3    gamma0         a        e0
         2    4570.0      1.49       0.0       0.0      1.93       0.5       0.0
$ V0,unused,LCID
$#      v0    unused      lcid
       1.0                   0
*EOS_GRUNEISEN
$ EOSID,C,S1,S2,S3,GAMMA0,A,E0
$#   eosid         c        s1        s2        s3    gamma0         a        e0
         3    5328.0     1.338       0.0       0.0       2.0      0.48       0.0
$ V0,unused,LCID
$#      v0    unused      lcid
       1.0                   0
*EOS_GRUNEISEN
$ EOSID,C,S1,S2,S3,GAMMA0,A,E0
$#   eosid         c        s1        s2        s3    gamma0         a        e0
         4    3940.0     1.489       0.0       0.0      2.02      0.47       0.0
$ V0,unused,LCID
$#      v0    unused      lcid
       1.0                   0
*EOS_GRUNEISEN
$ EOSID,C,S1,S2,S3,GAMMA0,A,E0
$#   eosid         c        s1        s2        s3    gamma0         a        e0
         5    4570.0      1.49       0.0       0.0      1.93       0.5       0.0
$ V0,unused,LCID
$#      v0    unused      lcid
       1.0                   0
$
*END
