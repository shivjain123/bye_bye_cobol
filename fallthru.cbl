       IDENTIFICATION DIVISION.
       PROGRAM-ID. FALLTEST.
       PROCEDURE DIVISION.
       FIRST-PARA.
           DISPLAY 'ONE'.
           PERFORM WORKER.
           DISPLAY 'BACK'.
       SECOND-PARA.
           DISPLAY 'TWO'.
       THIRD-PARA.
           DISPLAY 'THREE'.
           STOP RUN.
       WORKER.
           DISPLAY 'WORK'.