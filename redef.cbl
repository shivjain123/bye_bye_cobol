       IDENTIFICATION DIVISION.
       PROGRAM-ID. REDEFTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-DATE-PARTS.
          05 WS-YYYY      PIC X(04).
          05 WS-DASH-1    PIC X(01).
          05 WS-MM        PIC X(02).
          05 WS-DASH-2    PIC X(01).
          05 WS-DD        PIC X(02).
       01 WS-DATE-FULL REDEFINES WS-DATE-PARTS PIC X(10).
       PROCEDURE DIVISION.
           MOVE '2025-04-29' TO WS-DATE-FULL.
           DISPLAY 'YEAR : ' WS-YYYY.
           DISPLAY 'MONTH: ' WS-MM.
           DISPLAY 'DAY  : ' WS-DD.
           MOVE '1999' TO WS-YYYY.
           DISPLAY 'FULL : ' WS-DATE-FULL.
           STOP RUN.