       IDENTIFICATION DIVISION.
       PROGRAM-ID. THRUTEST.
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY 'START'.
           PERFORM STEP-A THRU STEP-C.
           DISPLAY 'AFTER'.
           STOP RUN.
       STEP-A.
           DISPLAY 'A'.
       STEP-B.
           DISPLAY 'B'.
       STEP-C.
           DISPLAY 'C'.
       STEP-D.
           DISPLAY 'D'.